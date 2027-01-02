import re
import ast
import hashlib
import textwrap
import json
import os
import zipfile
from datetime import datetime, timedelta, timezone
import traceback
import pandas as pd
import streamlit as st
from io import BytesIO, StringIO

st.set_page_config(page_title="Distribution", layout="wide")

T = {
    "bundle_lbl": "الباقة",
    "up_agents": "\u0627\u0631\u0641\u0639 \u062a\u0642\u0631\u064a\u0631 \u0627\u0644\u0648\u0643\u0644\u0627\u0621",
    "sheet": "\u0634\u064a\u062a",
    "agents": "\u0627\u0644\u0648\u0643\u0644\u0627\u0621",
    "office_name": "\u0627\u0633\u0645 \u0627\u0644\u0645\u0643\u062a\u0628",
    "office_no": "\u0631\u0642\u0645 \u0627\u0644\u0645\u0643\u062a\u0628",
    "unmatched": "\u063a\u064a\u0631 \u0645\u0637\u0627\u0628\u0642",
    "download": "\u062a\u062d\u0645\u064a\u0644 \u0627\u0644\u0646\u062a\u064a\u062c\u0629 (\u0625\u0643\u0633\u0644)",
    "up_bnd": "\u0627\u0631\u0641\u0639 \u062a\u0642\u0631\u064a\u0631 \u0627\u0644\u0628\u0627\u0642\u0627\u062a",
    "bnd": "\u0627\u0644\u0628\u0627\u0642\u0627\u062a",
    "bnd_info": "\u0627\u0644\u0628\u0627\u0642\u0627\u062a: \u0639\u062f\u062f \u0627\u0644\u0635\u0641\u0648\u0641",
    "bnd_unknown": "\u0628\u0627\u0642\u0627\u062a \u063a\u064a\u0631 \u0645\u0639\u0631\u0648\u0641\u0629",
    "bnd_col": "\u0639\u0645\u0648\u062f \u0627\u0633\u0645 \u0627\u0644\u0628\u0627\u0642\u0629",
    "bnd_noname": "\u0645\u0627 \u0644\u0642\u064a\u062a \u0639\u0645\u0648\u062f \u0627\u0633\u0645 \u0627\u0644\u0628\u0627\u0642\u0629 \u0628\u062a\u0642\u0631\u064a\u0631 \u0627\u0644\u0628\u0627\u0642\u0627\u062a",
    "bnd_unames": "\u0628\u0627\u0642\u0627\u062a \u063a\u064a\u0631 \u0645\u0639\u0631\u0648\u0641\u0629 \u0627\u0646\u0636\u0627\u0641\u062a \u0628\u0623\u0633\u0645\u0627\u0626\u0647\u0627",
    "bnd_empty": "\u0645\u0627 \u0644\u0642\u064a\u062a \u0628\u0627\u0642\u0627\u062a \u0645\u0637\u0627\u0628\u0642\u0629 \u0644\u062e\u0637\u0648\u0637 \u0645\u0648\u0632\u0639\u0629",
    "bnd_nomatch": "\u063a\u064a\u0631 \u0645\u0637\u0627\u0628\u0642\u0629 \u0644\u0644\u0648\u0643\u0644\u0627\u0621",
    "brand": "\u0628\u0631\u064a\u0642 \u0627\u0644\u0627\u0646\u0648\u0627\u0631",
    "rep": "\u0627\u0633\u0645 \u0627\u0644\u0645\u0646\u062f\u0648\u0628",
    "loading": "\u062c\u0627\u0631\u064a \u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0645\u0644\u0641 (\u0645\u0631\u0629 \u0648\u062d\u062f\u0629 \u0628\u0633)",
    "bnd_typed": "\u0635\u0641\u0648\u0641 \u0646\u0648\u0639 \u062e\u0637\u0647\u0627 \u0645\u0639\u0631\u0648\u0641 (\u0645\u0646 \u0639\u0645\u0648\u062f H)",
    "bnd_drop": "\u0628\u0627\u0642\u0627\u062a \u0627\u0646\u0641\u0635\u0644\u062a \u0644\u062d\u0642\u0644 \u0645\u0646\u0641\u0635\u0644 (\u062e\u0637 \u0631\u064a\u062f \u0645\u0633\u0648\u064a \u064a\u0648\u0632 / \u062e\u0637 \u064a\u0648\u0632 \u0645\u0633\u0648\u064a \u0631\u064a\u062f)",
    "mm_red_use": "\u062e\u0637 \u0631\u064a\u062f \u0645\u0633\u0648\u064a \u064a\u0648\u0632",
    "mm_use_red": "\u062e\u0637 \u064a\u0648\u0632 \u0645\u0633\u0648\u064a \u0631\u064a\u062f",
    "read_fail": "\u062a\u0639\u0630\u0631 \u0642\u0631\u0627\u0621\u0629 \u0627\u0644\u0645\u0644\u0641",
    "preview": "\u0645\u0639\u0627\u064a\u0646\u0629 \u0623\u0648\u0644 5 \u0635\u0641\u0648\u0641",
    "err": "\u062d\u062f\u062b \u062e\u0637\u0623",
    "q_required": "\u062a\u0642\u0631\u064a\u0631 \u0627\u0644\u0648\u0643\u0644\u0627\u0621 \u0625\u062c\u0628\u0627\u0631\u064a\u060c \u0627\u0631\u0641\u0639\u0647 \u062d\u062a\u0649 \u064a\u0634\u062a\u063a\u0644 \u0627\u0644\u062d\u0633\u0627\u0628 (\u0628\u0627\u0642\u064a \u0627\u0644\u062a\u0642\u0627\u0631\u064a\u0631 \u0627\u062e\u062a\u064a\u0627\u0631\u064a\u0629)",
}


# ===== monthly distribution sheet settings =====

# ===== Bundles report (A = office number, H = sub-type) =====
BND_OFFICE_COL = 0   # bundles: A = office number (matched with agents B)
BND_SUB_COL = 7

# line type is read from column H (SIM type): red line = usim-prp / usim-prp2, use line = usim-yout
LINE_RED_KEYS = ("usim-prp",)
LINE_USE_KEYS = ("usim-yout",)

# one label for: tesla new data bundle daily / daily300mb / weekly3gb
BUNDLE_300_TESLA = "\u0628\u0627\u0642\u0629 300 \u0648\u062a\u0633\u0644\u0627 \u06483\u0643\u064a\u0643\u0627"
BUNDLE_IRAN = "\u0628\u0627\u0642\u0629 \u0627\u064a\u0631\u0627\u0646"
BUNDLE_MISC = "\u0628\u0627\u0642\u0627\u062a \u0645\u062a\u0641\u0631\u0642\u0629"
BUNDLE_PUBG = "\u0628\u0648\u0628\u062c\u064a"
BUNDLE_RED20 = "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 20"
BUNDLE_YOOZ20 = "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 20"

BUNDLE_DIRECT = {
    "red 15,000 monthly package": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 15",
    "red 15 4 weeks": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 15",
    "red 15 for 12 weeks": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 15",
    "red 15 for 3 months": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 15",
    "red 30 4 weeks": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f \u0634\u0647\u0631\u064a 30",
    "red 30 for 12 weeks": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f \u0634\u0647\u0631\u064a 30",
    "red 30,000 monthly package": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f \u0634\u0647\u0631\u064a 30",
    "yooz 30 mix": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 30",
    "yooz 30 extra voice": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 30",
    "red 25 for 12 weeks": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 25",
    "red 25,000 monthly package": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 25",
    "yooz 5 mix": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0627\u0645 5",
    "yooz 10 mix": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 10",
    "yooz 15 extra data-3 months": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "yooz 15 extra voice-3 months": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "red 30 for 3 months": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f \u0634\u0647\u0631\u064a 30",
    "yooz 40 extra data": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 40",
    "yooz 10 extra voice": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 10",
    "yooz 10 extra data": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 10",
    "yooz 20 extra data": BUNDLE_YOOZ20,
    "yooz 25 extra voice": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 25",
    "yooz 25 extra data-3 months": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 25",
    "yooz 25 extra voice-3 months": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 25",
    "yooz 30 extra data-3 months": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 30",
    "red 20 for 3 months": BUNDLE_RED20,
    "red 20,000 monthly package": BUNDLE_RED20,
    "red 25 for 3 months": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 25",
    "monthly5gb": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0645\u064a\u0629",
    "weekly iran & uae package": BUNDLE_IRAN,
    "tesla new data bundle weekly": BUNDLE_MISC,
    "passport package 10gb": BUNDLE_MISC,
    "daily iran & uae package": BUNDLE_MISC,
    "pubg": BUNDLE_PUBG,
    "tesla new data bundle daily": BUNDLE_300_TESLA,
    "daily300mb": BUNDLE_300_TESLA,
    "weekly3gb": BUNDLE_300_TESLA,
    "daily300mb weekly3gb": BUNDLE_300_TESLA,
    "unlimited daily 4g": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0645\u064a\u0629",
    "monthly10gb": "\u0628\u0627\u0642\u0629 \u0625\u0646\u062a\u0631\u0646\u062a \u0634\u0647\u0631\u064a\u0629 \u0628\u0644\u0627 \u062d\u062f\u0648\u062f",
    "yooz 15-extra voice for 12 weeks": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "yooz 15 extra voice": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "yooz 15 mix": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "yooz 15-extra data for 12 weeks": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "yooz 15 extra data": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "yooz 30 extra data": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 30",
    "yooz 25 extra data": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 25",
    "yooz 25 mix": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 25",
    "yooz 5 extra voice": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0627\u0645 5",
    "yooz 5 extra data": "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0627\u0645 5",
    "red 5,000 weekly package": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 5",
    "red 10,000 for 20 days": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 10",
    "red 25 4 weeks": "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 25",
}

BUNDLE_SPLIT = {
    "unlimited weekly 4g": {
        "base": "\u0628\u0627\u0642\u0629 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 12000 \u0628\u0644\u0627 \u062d\u062f\u0648\u062f",
        "sub": [
            ("usim-gprs-pkg", "\u0628\u0627\u0642\u0629 \u0646\u062a \u0623\u0633\u0628\u0648\u0639\u064a\u0629 12000"),
            ("usim-prp2", "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0631\u064a\u062f 12000 \u0623\u0633\u0628\u0648\u0639\u064a\u0629"),
            ("usim-yout", "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 12000"),
        ],
    },
    "unlimited 4g bundle": {
        "base": "\u0628\u0627\u0642\u0629 \u0623\u0631\u0628\u0639\u064a\u0646",
        "sub": [
            ("usim-gprs-pkg", "\u0628\u0627\u0642\u0629 \u0646\u062a \u0623\u0633\u0628\u0648\u0639\u064a\u0629 40"),
            ("usim-prp2", "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0631\u064a\u062f 40 \u0623\u0633\u0628\u0648\u0639\u064a\u0629"),
            ("usim-yout", "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 40"),
            ("usim-40kv", "\u0628\u0627\u0642\u0629 \u0646\u062a \u0634\u0647\u0631\u064a 40"),
        ],
    },
    "unlimited premium package fup": {
        "base": None,   # premium with unknown sub-type: dropped
        "sub": [
            ("usim-gprs-rtr2", "\u0628\u0627\u0642\u0629 \u0631\u0627\u0648\u062a\u0631 110"),
            ("usim-40kv", "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0646\u062a \u0623\u0628\u0648 40 \u0628\u062a\u0639\u0628\u0626\u0629 50"),
            ("usim-prp2", "\u0628\u0627\u0642\u0629 \u0628\u0631\u064a\u0645\u064a\u0648\u0645 \u0631\u064a\u062f"),
            ("usim-prp", "\u0628\u0627\u0642\u0629 \u0628\u0631\u064a\u0645\u064a\u0648\u0645 \u0631\u064a\u062f"),
        ],
    },
}

BUNDLE_ORDER = [
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 5",
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 10",
    "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0631\u064a\u062f 12000 \u0623\u0633\u0628\u0648\u0639\u064a\u0629",
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 15",
    BUNDLE_RED20,
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 25",
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f \u0634\u0647\u0631\u064a 30",
    "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0631\u064a\u062f 40 \u0623\u0633\u0628\u0648\u0639\u064a\u0629",
    "\u0628\u0627\u0642\u0629 \u0628\u0631\u064a\u0645\u064a\u0648\u0645 \u0631\u064a\u062f",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0627\u0645 5",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 10",
    BUNDLE_YOOZ20,
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 12000",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 25",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 30",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 40",
    "\u0628\u0627\u0642\u0629 \u0646\u062a \u0623\u0633\u0628\u0648\u0639\u064a\u0629 12000",
    "\u0628\u0627\u0642\u0629 \u0646\u062a \u0623\u0633\u0628\u0648\u0639\u064a\u0629 40",
    "\u0628\u0627\u0642\u0629 \u0646\u062a \u0634\u0647\u0631\u064a 40",
    "\u0628\u0627\u0642\u0629 \u0625\u0646\u062a\u0631\u0646\u062a \u0634\u0647\u0631\u064a\u0629 \u0628\u0644\u0627 \u062d\u062f\u0648\u062f",
    "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0646\u062a \u0623\u0628\u0648 40 \u0628\u062a\u0639\u0628\u0626\u0629 50",
    "\u0628\u0627\u0642\u0629 \u0631\u0627\u0648\u062a\u0631 110",
    "\u0628\u0627\u0642\u0629 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 12000 \u0628\u0644\u0627 \u062d\u062f\u0648\u062f",
    "\u0628\u0627\u0642\u0629 \u0623\u0631\u0628\u0639\u064a\u0646",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0645\u064a\u0629",
    BUNDLE_300_TESLA,
    BUNDLE_IRAN,
    BUNDLE_PUBG,
    BUNDLE_MISC,
]

BUNDLE_FAMILY = {}
for _lbl in [
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f \u0634\u0647\u0631\u064a 30",
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 5",
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 10",
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 15",
    BUNDLE_RED20,
    "\u0628\u0627\u0642\u0629 \u0631\u064a\u062f 25",
    "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0631\u064a\u062f 12000 \u0623\u0633\u0628\u0648\u0639\u064a\u0629",
    "\u0628\u0627\u0642\u0629 \u062e\u0637 \u0631\u064a\u062f 40 \u0623\u0633\u0628\u0648\u0639\u064a\u0629",
    "\u0628\u0627\u0642\u0629 \u0628\u0631\u064a\u0645\u064a\u0648\u0645 \u0631\u064a\u062f",
]:
    BUNDLE_FAMILY[_lbl] = "red"
for _lbl in [
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0627\u0645 5",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 10",
    BUNDLE_YOOZ20,
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 15000",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 25",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 30",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 12000",
    "\u0628\u0627\u0642\u0629 \u064a\u0648\u0632 \u0623\u0633\u0628\u0648\u0639\u064a\u0629 40",
]:
    BUNDLE_FAMILY[_lbl] = "use"


SKIP_BUNDLE = "__skip__"   # bundle rows that are intentionally dropped

XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def last10(num):
    if pd.isna(num):
        return None
    s = str(num).strip()
    if re.fullmatch(r"\d+\.0+", s):
        s = s.split(".")[0]
    elif re.fullmatch(r"\d+(\.\d+)?[eE]\+?\d+", s):
        try:
            s = str(int(float(s)))
        except Exception:
            pass
    s = re.sub(r"\D", "", s)
    if s:
        return s[-10:]
    return None


# an office can have two (or more) numbers in the same cell of the agents file: 0770.../0771...
# all of them count for the same office, shown under the first one. filled from the agents file on every run
OFFICE_ALIAS = {}


def numbers_in(x):
    # all the office numbers written in one cell
    if pd.isna(x):
        return []
    t = str(x).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    long_ones = re.findall(r"\d{10,}", t)
    if len(long_ones) == 1 and re.fullmatch(r"(?:07\d{9}){2,}", long_ones[0]):
        long_ones = re.findall(r"07\d{9}", long_ones[0])   # written without anything between them
    if len(long_ones) < 2:
        parts = [q for q in re.split(r"[/\\,،;|&\n]|\s-\s|\sو\s?", t) if len(re.sub(r"\D", "", q)) >= 4]
        long_ones = parts if len(parts) >= 2 else [t]
    out = []
    for n in long_ones:
        k = last10(n)
        if k and k not in out:
            out.append(k)
    return out


def set_office_alias(*cols):
    # numbers written together in one cell (in any of these columns) are one office.
    # the first column (agents) decides which number is shown
    group = {}

    def root(n):
        while group[n] != n:
            n = group[n]
        return n

    for pos, col in enumerate(cols):
        for x in col:
            nums = numbers_in(x)
            if pos > 0:
                nums = [n for n in nums if len(n) == 10]
                if len(nums) < 2:
                    continue
            for n in nums:
                group.setdefault(n, n)
            for n in nums[1:]:
                a, b = root(nums[0]), root(n)
                if a != b:
                    # the older number (seen first) stays the main one
                    order = {k: i for i, k in enumerate(group)}
                    a, b = sorted((a, b), key=order.get)
                    group[b] = a
    OFFICE_ALIAS.clear()
    OFFICE_ALIAS.update({n: root(n) for n in group})


def office_key(x):
    nums = numbers_in(x)
    for n in nums:
        if n in OFFICE_ALIAS:
            return OFFICE_ALIAS[n]
    return nums[0] if nums else None


def letter_of(i):
    if i < 26:
        return chr(65 + i)
    return str(i)


def letters_in(vals):
    # True for values that contain letters (plain re: some pandas versions reject this pattern)
    return vals.map(lambda x: re.search(r"[A-Za-z\u0600-\u06FF]", str(x)) is not None)


def detect_kind(raw):
    head = raw[:2048]
    if head[:4] == b"PK\x03\x04":
        return "xlsx"
    if head[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        return "xls"
    low = head.lower()
    if b"<html" in low or b"<table" in low or b"<!doctype" in low:
        return "html"
    return "csv"


def decode_text(raw):
    if raw[:3] == b"\xef\xbb\xbf":
        return raw.decode("utf-8-sig", errors="ignore")
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", errors="ignore")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1256", errors="ignore")


def read_any(raw, kind):
    if kind == "xlsx":
        return pd.read_excel(BytesIO(raw), sheet_name=None, dtype=str, engine="openpyxl")
    if kind == "xls":
        return pd.read_excel(BytesIO(raw), sheet_name=None, dtype=str, engine="xlrd")
    text = decode_text(raw)
    if kind == "html":
        tables = pd.read_html(StringIO(text))
        return {"sheet1": tables[0].astype(str)}
    head = text[:4096]
    sep = ","
    if head.count("\t") > head.count(","):
        sep = "\t"
    return {"sheet1": pd.read_csv(StringIO(text), sep=sep, dtype=str)}


@st.cache_data(show_spinner=T["loading"], max_entries=16)
def read_cached(raw, kind):
    # each file is parsed once; reruns of the page reuse the saved result
    return read_any(raw, kind)


def load_report(file, label):
    raw = file.getvalue()
    kind = detect_kind(raw)
    try:
        return read_cached(raw, kind)
    except Exception as e:
        st.error(T["read_fail"] + " (" + label + ", " + kind + "): " + str(e))
        return None


def norm_name(x):
    if pd.isna(x):
        return ""
    return re.sub(r"\s+", " ", str(x)).strip().lower()


def classify_bundle(name_n, sub_n):
    if name_n in BUNDLE_SPLIT:
        spec = BUNDLE_SPLIT[name_n]
        for key, label in spec["sub"]:
            if key in sub_n:
                return label
        if spec["base"] is None:
            return SKIP_BUNDLE
        return spec["base"]
    hit = BUNDLE_DIRECT.get(name_n)
    if hit is not None:
        return hit
    return classify_by_pattern(name_n)


# Pattern fallback: any "yooz N ..." / "red N ..." variant (extra data / extra voice / mix,
# with or without "-3 months", "for 12 weeks", ...) goes to the existing bundle of the same N.
# If there is no existing bundle for that N, the name stays under its own name.
YOOZ_N_LABEL = {
    "5": "باقة يوز ام 5",
    "10": "باقة يوز 10",
    "15": "باقة يوز 15000",
    "20": BUNDLE_YOOZ20,
    "25": "باقة يوز 25",
    "30": "باقة يوز 30",
    "40": "باقة يوز أسبوعية 40",
}
RED_N_LABEL = {
    "5": "باقة ريد 5",
    "10": "باقة ريد 10",
    "15": "باقة ريد 15",
    "20": BUNDLE_RED20,
    "25": "باقة ريد 25",
    "30": "باقة ريد شهري 30",
}
YOOZ_PATTERN = re.compile(
    r"^yooz (\d+)[ -]?(?:extra (?:voice|data)|mix)(?:[ -]*(?:for )?\d+ (?:months?|weeks?|days?))?$"
)
RED_PATTERN = re.compile(
    r"^red (\d+)(?:,000)? (?:monthly package|weekly package|\d+ weeks?|for \d+ (?:months?|weeks?|days?))$"
)


def classify_by_pattern(name_n):
    m = YOOZ_PATTERN.match(name_n)
    if m:
        return YOOZ_N_LABEL.get(m.group(1))
    m = RED_PATTERN.match(name_n)
    if m:
        return RED_N_LABEL.get(m.group(1))
    return None


def line_family_of(sub_n):
    # type of the line from column H: red / use / None (unknown)
    for k in LINE_RED_KEYS:
        if k in sub_n:
            return "red"
    for k in LINE_USE_KEYS:
        if k in sub_n:
            return "use"
    return None


def bundle_family_of(label, name_n):
    # family of the bundle: red / use / None (net and others)
    fam = BUNDLE_FAMILY.get(label)
    if fam is not None:
        return fam
    if name_n.startswith("red"):
        return "red"
    if name_n.startswith("yooz"):
        return "use"
    return None


def detect_bundle_col(b):
    known = set(BUNDLE_DIRECT) | set(BUNDLE_SPLIT)
    best = None
    best_score = 0
    for i in range(b.shape[1]):
        score = int(b.iloc[:, i].map(norm_name).isin(known).sum())
        if score > best_score:
            best = i
            best_score = score
    return best, best_score


PICKED = {}   # file label -> name of the opened sheet


def pick_sheet(sheets, label, wanted=None):
    names = list(sheets.keys())
    if len(names) == 1:
        PICKED[label] = names[0]
        return sheets[names[0]]
    first = 0
    if wanted is not None:
        # open on the first sheet that has the wanted header in its first rows
        for i, nm in enumerate(names):
            top = [list(sheets[nm].columns)] + sheets[nm].head(15).values.tolist()
            if any(wanted(x) for row in top for x in row if not pd.isna(x)):
                first = i
                break
    chosen = st.selectbox(T["sheet"] + " " + label, names, index=first, key="sheet3_" + label + str(first))
    PICKED[label] = chosen
    return sheets[chosen]


# ===== matching by office NAME, for files without the office number =====
def name_key(x):
    # same office written a little differently: أ/ا , ة/ه , ى/ي , spaces, marks, the word "مكتب"
    if pd.isna(x):
        return ""
    t = re.sub(r"[\u064B-\u0652\u0640]", "", str(x)).lower()
    t = re.sub("[أإآ]", "ا", t).replace("ة", "ه").replace("ى", "ي")
    t = t.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    words = re.sub(r"[^\w]+|_", " ", t).split()
    if len(words) > 1 and words[0] in ("مكتب", "المكتب", "office"):
        words = words[1:]
    return " ".join(words)


# words that do not tell one office from another
GENERIC_WORDS = {"مكتب", "محل", "مركز", "شركه", "موبايل", "للموبايل", "موبايلات", "اتصالات", "للاتصالات", "هاتف",
                 "للهواتف", "هواتف", "office", "mobile", "phone", "center"}
JOIN_WORDS = {"ابو", "ام", "عبد", "ابن", "بن"}   # "ابو علي" is one name, not "علي"


def name_words(x):
    # the words that matter in a name, without "ال": "مكتب الهدى" -> {هدي}
    out, pre = [], ""
    for w in name_key(x).split():
        if w in JOIN_WORDS:
            pre += w
            continue
        if w not in GENERIC_WORDS:
            if len(w) > 4 and w.startswith("ال"):
                w = w[2:]
            if w not in GENERIC_WORDS:
                out.append(pre + w)
        pre = ""
    if pre:
        out.append(pre)
    return frozenset(out)


class NameMatcher:
    # finds the office of a written name: 1) same name  2) same words without "ال" / "مكتب"
    # 3) part of the name (هدى شوملي <-> الهدى). if more than one office fits, none is chosen
    def __init__(self, agents_df):
        self.exact, self.words, self.title = {}, [], {}
        for k, nm in zip(agents_df["key"], agents_df[T["office_name"]]):
            self.title[k] = "" if pd.isna(nm) else str(nm).strip()
            nk = name_key(nm)
            if nk:
                self.exact.setdefault(nk, []).append(k)
                self.words.append((name_words(nm), k))
        self.cache = {}

    def find(self, x):
        # returns (office number or None, "same" / "part" / "many" / "none", offices that fit)
        nk = name_key(x)
        if nk not in self.cache:
            self.cache[nk] = self._find(nk, x)
        return self.cache[nk]

    def _find(self, nk, x):
        if not nk:
            return None, "none", []
        hit = self.exact.get(nk, [])
        if not hit:
            w = name_words(x)
            if not w:
                return None, "none", []
            hit = [k for a, k in self.words if a == w]
            if not hit:
                part = [(len(a & w), k) for a, k in self.words if a and (a < w or w < a)]
                top = max([n for n, _ in part] or [0])
                hit = [k for n, k in part if n == top]
                if len(hit) == 1:
                    return hit[0], "part", hit
        if len(hit) == 1:
            return hit[0], "same", hit
        return None, ("many" if hit else "none"), hit


def find_name_col(df, matcher):
    # the column that holds the most different office names. returns (position, how many)
    best, n_best = None, 0
    for i in range(df.shape[1]):
        vals = pd.Series(df.iloc[:, i].dropna().unique())
        vals = vals[letters_in(vals)].head(300) if len(vals) else vals
        n = len({matcher.find(v)[0] for v in vals} - {None})
        if n > n_best:
            best, n_best = i, n
    return best, n_best


def fill_keys_by_name(df, keys, agents_df, label, name_col=None):
    # rows with a real office number stay as they are; the others are matched by the office name.
    # a name that is not matched stays under its own name, so nothing is lost
    matcher = NameMatcher(agents_df)
    known = set(agents_df["key"])
    weak = keys.map(lambda k: k is None or pd.isna(k) or (k not in known and len(k) < 7)).astype(bool)
    if not weak.any():
        return keys
    if name_col is None:
        name_col, _ = find_name_col(df, matcher)
    if name_col is None:
        return keys
    raw = df.iloc[:, name_col].map(lambda x: None if pd.isna(x) or not str(x).strip() else str(x).strip())
    out = keys.astype(object).copy()
    parts, many, lost = {}, {}, {}
    n_ok = 0
    for idx in raw.index[weak & raw.notna()]:
        nm = raw[idx]
        k, how, fits = matcher.find(nm)
        if k is None:
            out[idx] = nm
            if how == "many":
                many[nm] = fits
            else:
                lost[nm] = 1
        else:
            out[idx] = k
            n_ok += 1
            if how == "part":
                parts[nm] = k
    if n_ok:
        st.info(label + ": انطابقت المكاتب بالاسم من عمود " + letter_of(name_col) + " (" + str(n_ok) + " صف)")
    if parts:
        with st.expander(label + ": أسماء انطابقت بالتقريب (" + str(len(parts)) + ")، راجعها", expanded=True):
            st.dataframe(pd.DataFrame({
                "المكتوب بالملف": list(parts),
                "انحسب على مكتب": [matcher.title[k] for k in parts.values()],
                T["office_no"]: list(parts.values()),
            }), hide_index=True)
    if many:
        st.warning(label + ": أسماء تنطبق على أكثر من مكتب، اكتب الاسم الكامل أو الرقم: " + " | ".join(
            nm + " (" + " ، ".join(matcher.title[k] for k in fits[:4]) + ")" for nm, fits in list(many.items())[:10]))
    if lost:
        st.warning(label + ": أسماء ما لقيتها بملف الوكلاء (" + str(len(lost)) + "): " + " ، ".join(list(lost)[:10]))
    return out


BUNDLE_ROWS = {}


def line_numbers(bnd):
    # the column of the phone line in the bundles report (many different 10 digit numbers), or empty
    best, best_n = None, 2 * bnd.iloc[:, BND_OFFICE_COL].nunique()
    for i in range(bnd.shape[1]):
        if i == BND_OFFICE_COL:
            continue
        vals = bnd.iloc[:, i].dropna()
        keys = vals.head(300).map(last10)
        if len(keys) == 0 or keys.map(lambda k: isinstance(k, str) and len(k) == 10 and k[0] == "7").astype(bool).mean() < 0.8:
            continue
        if vals.nunique() > best_n:
            best, best_n = i, vals.nunique()
    return bnd.iloc[:, best].map(last10) if best is not None else pd.Series(None, index=bnd.index, dtype=object)


def compute(agents, bnd):
    # the bundles table: one row per office, one column per bundle
    have_agents = True
    agents_df = simple_agents(agents)

    bnd_msg = None
    bnd_warn = None
    bundle_df = None
    if bnd is not None:
        name_idx, hits = detect_bundle_col(bnd)
        if name_idx is None:
            st.error(T["bnd_noname"])
        else:
            if bnd.shape[1] > BND_SUB_COL:
                sub_vals = bnd.iloc[:, BND_SUB_COL].map(norm_name)
            else:
                sub_vals = ""
            b = pd.DataFrame({
                "key": bnd.iloc[:, BND_OFFICE_COL].apply(office_key),
                "name": bnd.iloc[:, name_idx].map(norm_name),
                "sub": sub_vals,
            })
            b_total = len(b)
            b["label"] = [classify_bundle(n, s2) for n, s2 in zip(b["name"], b["sub"])]
            # names that are not in the lists keep their own (original) name as a column
            raw_names = bnd.iloc[:, name_idx].map(
                lambda x: "" if pd.isna(x) else re.sub(r"\s+", " ", str(x)).strip()
            )
            first_seen = {}
            for nm_n, nm_raw in zip(b["name"], raw_names):
                if nm_n and nm_n not in first_seen:
                    first_seen[nm_n] = nm_raw
            is_unknown = b["label"].isna() & (b["name"] != "")
            b.loc[is_unknown, "label"] = b.loc[is_unknown, "name"].map(first_seen)
            unknown = b.loc[is_unknown, "label"].value_counts().head(8)
            b_unknown = int(is_unknown.sum())
            # bundles without an office number: not in the office tables, but they count for the investor
            lost = b[b["key"].isna() & b["label"].notna() & (b["label"] != SKIP_BUNDLE)]
            BUNDLE_ROWS["no_office"] = lost[["label"]].assign(key="بدون رقم", lfam=lost["sub"].map(line_family_of), bfam=None)
            b = b.dropna(subset=["label", "key"])
            b = b[b["label"] != SKIP_BUNDLE]

            # red line with any non-red bundle -> separate field "red line did use";
            # use line with any non-use bundle -> separate field "use line did red".
            # these rows are taken out of the normal bundle columns and counted per office
            b["lfam"] = b["sub"].map(line_family_of)
            b["bfam"] = [bundle_family_of(lb, nm) for lb, nm in zip(b["label"], b["name"])]
            bad_ru = (b["lfam"] == "red") & (b["bfam"] != "red")
            bad_ur = (b["lfam"] == "use") & (b["bfam"] != "use")
            # every bundle with its real name, for the commissions and the fines
            BUNDLE_ROWS["rows"] = b[["key", "label", "lfam", "bfam"]].assign(line=line_numbers(bnd).reindex(b.index))
            b_typed = int(b["lfam"].notna().sum())
            b_drop_ru = int(bad_ru.sum())
            b_drop_ur = int(bad_ur.sum())
            mm_ru_cnt = b.loc[bad_ru].groupby("key").size()
            mm_ur_cnt = b.loc[bad_ur].groupby("key").size()
            b = b[~(bad_ru | bad_ur)].copy()

            agent_keys = set(agents_df["key"])
            if have_agents:
                b_nomatch = int((~b["key"].isin(agent_keys)).sum())
            else:
                b_nomatch = 0

            if len(b) > 0:
                tbl = b.groupby(["key", "label"]).size().unstack(fill_value=0)
            else:
                tbl = pd.DataFrame()
            # offices that only have separated rows must still appear in the sheet
            all_keys = tbl.index.union(mm_ru_cnt.index).union(mm_ur_cnt.index)
            tbl = tbl.reindex(all_keys, fill_value=0)
            tbl[T["mm_red_use"]] = mm_ru_cnt.reindex(all_keys).fillna(0).astype(int)
            tbl[T["mm_use_red"]] = mm_ur_cnt.reindex(all_keys).fillna(0).astype(int)
            mm_cols = [T["mm_red_use"], T["mm_use_red"]]
            tbl.index.name = T["office_no"]
            tbl.columns.name = None
            tbl = tbl.reset_index()
            name_map5 = dict(zip(agents_df["key"], agents_df[T["office_name"]]))
            tbl.insert(0, T["office_name"], tbl[T["office_no"]].map(name_map5).fillna(T["unmatched"]))
            rep_map5 = dict(zip(agents_df["key"], agents_df[T["rep"]]))
            tbl.insert(2, T["rep"], tbl[T["office_no"]].map(rep_map5).fillna(""))
            ordered_b = [c for c in BUNDLE_ORDER if c in tbl.columns]
            # unknown names go after the known ones (most used first), under their own names
            extra_b = [c for c in tbl.columns
                       if c not in ordered_b and c not in mm_cols
                       and c not in (T["office_name"], T["office_no"], T["rep"])]
            extra_b.sort(key=lambda c: -int(tbl[c].sum()))
            ordered_b = ordered_b + extra_b
            # the two separated fields go last
            tbl = tbl[[T["office_name"], T["office_no"], T["rep"]] + ordered_b + mm_cols]
            tot_b = tbl[ordered_b + mm_cols].sum(axis=1)
            tbl = tbl.assign(_t=tot_b).sort_values("_t", ascending=False).drop(columns="_t")
            bundle_df = tbl.reset_index(drop=True)

            if hits == 0:
                bnd_warn = T["bnd_noname"]
            if len(unknown) > 0:
                names_txt = " ; ".join(str(k) + " (" + str(v) + ")" for k, v in unknown.items())
                bnd_warn = T["bnd_unames"] + ": " + names_txt
            col_letter = chr(65 + name_idx) if name_idx < 26 else str(name_idx)
            bnd_msg = (
                T["bnd_info"] + ": " + str(b_total)
                + " | " + T["bnd_unknown"] + ": " + str(b_unknown)
                + " | " + T["bnd_nomatch"] + ": " + str(b_nomatch)
                + " | " + T["bnd_col"] + ": " + col_letter
                + " | " + T["bnd_typed"] + ": " + str(b_typed)
                + " | " + T["bnd_drop"] + ": " + str(b_drop_ru) + " / " + str(b_drop_ur)
            )

    if bnd_msg is not None:
        st.info(bnd_msg)
    if bnd_warn is not None:
        st.warning(bnd_warn)
    return bundle_df


# ===== formatting settings (change here) =====
FONT_SIZE = 14
HEADER_LINE_CHARS = 19   # approx. characters per line in a header cell
HEADER_LINE_PT = 19      # height of one text line (points)
COL_WIDTH = 24
GRAY_BODY = "D9D9D9"
GRAY_HEADER = "A6A6A6"
YELLOW = "FFFF00"


def month_label(year, month):
    return str(month) + "-" + str(year)


def months_in(dates):
    # months found in a date column, newest first: [(year, month), ...]
    dt = dates.dropna()
    return sorted(set(zip(dt.dt.year.astype(int), dt.dt.month.astype(int))), reverse=True)


def pick_period(dates, first_dates):
    # which period to show: one month or from-to dates (used for the distribution and the top-up files).
    # dates = dates of all the files, first_dates = the file that decides the default month (its newest month)
    # returns ((first day, last day), label) or (None, None)
    months = months_in(dates)
    main_months = months_in(first_dates) or months
    if not months:
        st.error("ما لقيت تواريخ مقروءة بالملفات")
        return None, None
    mode = st.radio("الفترة المطلوبة", ["شهر كامل", "من تاريخ إلى تاريخ"], horizontal=True, key="period_mode")
    if mode == "شهر كامل":
        y, mo = st.selectbox("الشهر", months, index=months.index(main_months[0]), format_func=lambda t: month_label(*t), key="period_month")
        first = pd.Timestamp(year=y, month=mo, day=1)
        return (first, first + pd.offsets.MonthEnd(0)), "شهر " + month_label(y, mo)
    y, mo = main_months[0]
    first = pd.Timestamp(year=y, month=mo, day=1)
    pc1, pc2 = st.columns(2)
    p_from = pc1.date_input("من", value=first.date(), key="period_from")
    p_to = pc2.date_input("إلى", value=(first + pd.offsets.MonthEnd(0)).date(), key="period_to")
    if p_to < p_from:
        st.error("تاريخ النهاية قبل تاريخ البداية")
        return None, None
    name = p_from.strftime("%d-%m-%y") + " إلى " + p_to.strftime("%d-%m-%y")
    return (p_from, p_to), name


@st.cache_data(show_spinner=False, max_entries=80)
def format_excel(df, extras=None, first_name="Sheet1", commas=False):
    # writes df (and optional extra sheet) to xlsx bytes: gray cells, yellow first column,
    # borders, centered text, equal column widths, font size 14
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    thin = Side(style="thin", color="000000")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    gray_body = PatternFill("solid", start_color=GRAY_BODY, end_color=GRAY_BODY)
    gray_head = PatternFill("solid", start_color=GRAY_HEADER, end_color=GRAY_HEADER)
    yellow = PatternFill("solid", start_color=YELLOW, end_color=YELLOW)

    def style_sheet(ws):
        for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                is_header = cell.row == 1
                cell.font = Font(size=FONT_SIZE, bold=is_header)
                if commas and not is_header and isinstance(cell.value, (int, float)) and not isinstance(cell.value, bool):
                    cell.number_format = "#,##0"   # thousands separator
                cell.alignment = center
                cell.border = border
                if cell.column == 1:
                    cell.fill = yellow
                elif is_header:
                    cell.fill = gray_head
                else:
                    cell.fill = gray_body
        for i in range(1, ws.max_column + 1):
            ws.column_dimensions[get_column_letter(i)].width = COL_WIDTH
        max_lines = 1
        for cell in ws[1]:
            if cell.value is not None:
                n = len(textwrap.wrap(str(cell.value), HEADER_LINE_CHARS)) or 1
                max_lines = max(max_lines, n)
        ws.row_dimensions[1].height = max_lines * HEADER_LINE_PT + 6
        ws.freeze_panes = "B2"
        if ws.max_row > 1 and ws.max_column > 0:
            ws.auto_filter.ref = ws.dimensions   # sort / filter buttons on the header row in Excel

    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=first_name)
        style_sheet(writer.sheets[first_name])
        if extras is not None:
            for sheet_name, sheet_df in extras:
                sheet_df.to_excel(writer, index=False, sheet_name=sheet_name)
                style_sheet(writer.sheets[sheet_name])
    return buf.getvalue()


def style_screen(df):
    # on-screen version of the same look (colors + centered text)
    first = df.columns[0]
    sty = df.style.set_properties(**{
        "background-color": "#D9D9D9",
        "color": "black",
        "text-align": "center",
        "font-size": "14px",
        "border": "1px solid black",
    })
    sty = sty.set_properties(subset=[first], **{"background-color": "#FFFF00"})
    return sty


def report_file_name(now=None):
    # file name = brand + yesterday's date (day-month), Iraq time (UTC+3)
    # example: today is the 11th of October -> "brand 10-10.xlsx"
    if now is None:
        now = datetime.now(timezone(timedelta(hours=3)))
    day = now - timedelta(days=1)
    return T["brand"] + " " + str(day.day) + "-" + str(day.month) + ".xlsx"


_TBL_SEEN = {}   # per script run: how many times each table layout was shown (to build stable widget keys)


def _table_controls(df, key):
    # sort + filter controls above a table. returns the filtered / sorted copy
    cols = [str(c) for c in df.columns]
    out = df.copy()
    out.columns = cols
    with st.expander("فرز وتصفية", expanded=False):
        c1, c2, c3 = st.columns([2, 2, 1])
        q = c1.text_input("بحث (بكل الأعمدة)", key=key + "_q")
        sort_col = c2.selectbox("فرز حسب", ["بدون"] + cols, key=key + "_s")
        desc = c3.radio("الترتيب", ["تنازلي", "تصاعدي"], horizontal=True, key=key + "_o") == "تنازلي"
        f1, f2 = st.columns([2, 3])
        fcol = f1.selectbox("تصفية حسب عمود", ["بدون"] + cols, key=key + "_fc")
        if fcol != "بدون":
            ser = out[fcol]
            num = pd.to_numeric(ser, errors="coerce")
            if pd.api.types.is_numeric_dtype(ser) and num.notna().any():
                lo, hi = float(num.min()), float(num.max())
                g1, g2 = f2.columns(2)
                v_lo = g1.number_input("من", value=lo, key=key + "_lo")
                v_hi = g2.number_input("إلى", value=hi, key=key + "_hi")
                out = out[(num >= v_lo) & (num <= v_hi)]
            else:
                vals = sorted(set(ser.astype(str)))
                if len(vals) <= 500:
                    pick = f2.multiselect("القيم", vals, key=key + "_v")
                    if pick:
                        out = out[ser.astype(str).isin(pick)]
                else:
                    f2.caption("قيم كثيرة، استخدم خانة البحث")
    if q.strip():
        qq = q.strip().lower()
        mask = pd.Series(False, index=out.index)
        for c in cols:
            mask = mask | out[c].astype(str).str.lower().str.contains(qq, regex=False, na=False)
        out = out[mask]
    if sort_col != "بدون":
        num = pd.to_numeric(out[sort_col], errors="coerce")
        if pd.api.types.is_numeric_dtype(out[sort_col]) or (num.notna().sum() >= out[sort_col].notna().sum() * 0.9 and num.notna().any()):
            out = out.assign(_k=num).sort_values("_k", ascending=not desc, kind="stable", na_position="last").drop(columns="_k")
        else:
            out = out.sort_values(sort_col, ascending=not desc, kind="stable", na_position="last")
    st.caption("عدد الصفوف: " + str(len(out)) + " من " + str(len(df)))
    return out


def table_button(df, name, key):
    # every table has its own Excel file: what is shown now, after the filter and the sorting
    if len(df) == 0 or len(df) > 20000:
        return
    try:
        excel_button("⬇️ تنزيل هذا الجدول", format_excel(df.reset_index(drop=True), first_name="الجدول", commas=True),
                     name + ".xlsx", key + "_dl")
    except Exception as e:
        st.caption("ما كدرت أسوي ملف هذا الجدول: " + str(e))


def _table_with_controls(df, key, commas=False, name="table"):
    shown = _table_controls(df, key)
    _render_table(shown, commas)
    table_button(shown, name, key)


if hasattr(st, "fragment"):
    # a fragment reruns only itself when a sort/filter widget changes, so the report on the page stays
    _table_with_controls = st.fragment(_table_with_controls)


def show_table(df, commas=False, name="table"):
    # table with sort + filter controls (small tables: only the table) and its own download button
    sig = "|".join(str(c) for c in df.columns)
    h = str(abs(hash(sig)) % 10**8)
    n = _TBL_SEEN.get(h, 0)
    _TBL_SEEN[h] = n + 1
    key = "tbl_" + h + "_" + str(n)
    if len(df) > 3000 or len(df) < 2 or len(df.columns) < 2:
        _render_table(df, commas)
        table_button(df, name, key)
        return
    _table_with_controls(df, key, commas, name)


def _render_table(df, commas=False):
    # shows the table on screen with the same look as the Excel file:
    # gray cells, yellow first column, borders, centered, equal widths, font 14
    if len(df) > 3000:
        st.dataframe(df, use_container_width=True)
        return
    try:
        def fmt(v):
            if isinstance(v, (int, float)) and not isinstance(v, bool) and v == v:
                if commas:
                    return "{:,}".format(int(v)) if v == int(v) else "{:,}".format(round(float(v), 2))
                if isinstance(v, float) and v == int(v):
                    return str(int(v))
            elif isinstance(v, float) and v == v and v == int(v):
                return str(int(v))
            return v

        sty = style_screen(df)
        sty = sty.hide(axis="index")
        sty = sty.format(fmt)
        total_w = 160 * len(df.columns)
        sty = sty.set_table_styles([
            {"selector": "table", "props": [
                ("border-collapse", "collapse"),
                ("table-layout", "fixed"),
                ("width", str(total_w) + "px"),
            ]},
            {"selector": "th", "props": [
                ("background-color", "#A6A6A6"),
                ("color", "black"),
                ("border", "1px solid black"),
                ("text-align", "center"),
                ("font-size", "14px"),
                ("padding", "6px"),
                ("word-wrap", "break-word"),
            ]},
            {"selector": "th.col_heading.col0", "props": [("background-color", "#FFFF00")]},
            {"selector": "td", "props": [("padding", "6px"), ("word-wrap", "break-word")]},
        ])
        html = sty.to_html()
        st.markdown('<div style="overflow-x:auto">' + html + "</div>", unsafe_allow_html=True)
    except Exception:
        st.dataframe(df, use_container_width=True)


# ===== top-up (credit) files =====
TBB_REC = "التبب المستلم من الشركة"
TBB_OFF = "التبب المستلم للمكاتب"
# usual columns (office number, amount): company file L and B, offices file A and I (header "التبب المستلم").
# if the column does not hold the right thing the page looks for it, and it can be changed by hand
REC_COLS = (11, 1)
OFF_COLS = (0, 8)


# numbers that are not offices (the shop): left out together with "شراء"
SHOP_NUMBERS = {"7722182818": "شوب"}


def is_received_head(h):
    # the header "التبب المستلم", also when written a little differently
    k = name_key(h)
    return "تبب" in k and "مستلم" in k and not any(w in k for w in ("سعر", "عموله", "عدد", "باقي", "فرق"))
THOUSANDS_LIMIT = 100000   # offices file: 7000 means 7,000,000. bigger written numbers are taken as they are
TBB_SUM = "ملخص الرصيد"

AMOUNT_WORDS = [("amount", 10), ("مبلغ", 10), ("value", 8), ("قيمة", 8), ("القيمه", 8), ("topup", 6), ("top up", 6),
                ("top-up", 6), ("recharge", 6), ("credit", 6), ("تبب", 6), ("رصيد", 5), ("total", 4), ("مجموع", 4)]
NOT_AMOUNT_WORDS = ["سعر", "price", "balance", "before", "after", "قبل", "بعد", "msisdn", "phone", "mobile", "number", "code",
                    "serial", "رقم", "هاتف", "تسلسل", "كود", "count", "عدد", "discount", "tax", "fee", "عمولة"]
DATE_WORDS = ["date", "time", "تاريخ", "وقت", "يوم"]
TOTAL_WORDS = {"total", "grand total", "sum", "المجموع", "مجموع", "الاجمالي", "الإجمالي", "المجموع الكلي"}
BAD_STATUS = r"^(?:fail|reject|cancel|revers|declin|فشل|فاشل|مرفوض|ملغ)"


def to_amount(col):
    txt = col.astype(str).str.replace(r"(?i)iqd|د\.ع|دينار|[,\s]", "", regex=True)
    txt = txt.map(lambda t: str(t).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789", "٬،")))
    # 7.500.000 or 7.500 written with dots between the thousands
    dots = txt.str.match(r"^-?\d{1,3}(?:\.\d{3})+$")
    txt = txt.where(~dots, txt.str.replace(".", "", regex=False))
    return pd.to_numeric(txt, errors="coerce")


def topup_dates(col):
    # year-first dates are read as they are; for 05/12/2026 the day is first
    # (unless reading the month first understands more rows)
    txt = col.astype(str).str.strip()
    iso = txt.str.match(r"\d{4}[-/]\d{1,2}[-/]\d{1,2}")
    other = ~iso & txt.str.match(r"\d{1,2}[-/. ][\dA-Za-z]{1,9}[-/. ]\d{2,4}")
    out = pd.Series(pd.NaT, index=col.index, dtype="datetime64[ns]")
    if iso.any():
        out[iso] = pd.to_datetime(txt[iso], format="mixed", errors="coerce")
    if other.any():
        parts = txt[other].str.extract(r"^(\d{1,2})[-/. ](\d{1,2})[-/. ]")
        month_first = (pd.to_numeric(parts[1]) > 12).sum() > (pd.to_numeric(parts[0]) > 12).sum()
        out[other] = pd.to_datetime(txt[other], format="mixed", dayfirst=not month_first, errors="coerce")
    return out


def fix_header(df):
    # some reports have a title above the real header row: find the header in the first rows
    def hits(vals):
        v = [norm_name(x) for x in vals]
        return any(w in x for x in v for w, _ in AMOUNT_WORDS) + any(w in x for x in v for w in DATE_WORDS)

    if hits(df.columns) == 2 or any(is_received_head(c) or name_key(c) == "رقم المكتب" for c in df.columns):
        return df
    for i in range(min(len(df), 15)):
        row = df.iloc[i]
        if (hits(row) == 2 or any(is_received_head(x) for x in row)) and row.notna().sum() >= 3:
            out = df.iloc[i + 1:].reset_index(drop=True)
            out.columns = ["Unnamed: " + str(j) if pd.isna(x) else str(x).strip() for j, x in enumerate(row)]
            return out
    return df


def is_purchase(df):
    # rows with "شراء" in the rep column of the file (only there): left out for now, kept in REMOVED
    bad = pd.Series(False, index=df.index)
    for i in range(df.shape[1]):
        h = norm_name(df.columns[i])
        if "مندوب" in h or "delegate" in h or h == "rep":
            bad = bad | df.iloc[:, i].map(lambda x: re.search(r"شرا[ءئ]|شرا$", name_key(x)) is not None).astype(bool)
    return bad


def guess_topup_cols(df, agents_df, usual):
    first_choice, amount_choice = usual
    # finds the office / amount / date columns. returns (office, amount, date, sure) ; None = not found
    heads = [norm_name(c) for c in df.columns]
    agent_keys = set(agents_df["key"])
    office, best = None, 0
    for i in range(df.shape[1]):
        n = len(set(df.iloc[:, i].apply(office_key).dropna()) & agent_keys)
        if n > best:
            office, best = i, n
    by_name, n_names = find_name_col(df, NameMatcher(agents_df))
    if n_names > best:
        office = by_name   # no office number in this file: use the office name
    if df.shape[1] > first_choice:
        # the column the user said the numbers are in: taken if it matches the agents or holds phone numbers
        vals = df.iloc[:, first_choice].dropna()
        phones = vals.astype(str).str.replace(r"\.0+$", "", regex=True).str.count(r"\d") >= 10
        phones = phones & topup_dates(vals).isna() if len(vals) else phones
        if set(vals.apply(office_key).dropna()) & agent_keys or (len(vals) and phones.mean() > 0.5):
            office = first_choice
    date, best = None, 0.0
    for i in range(df.shape[1]):
        vals = df.iloc[:, i].dropna()
        if i == office or len(vals) == 0:
            continue
        share = float(topup_dates(vals.head(300)).notna().mean())
        if share < 0.7:
            continue
        score = share + (1 if any(w in heads[i] for w in DATE_WORDS) else 0)
        if score > best:
            date, best = i, score
    amount, best, sure = None, None, False
    for i in range(df.shape[1]):
        vals = df.iloc[:, i].dropna()
        if i in (office, date) or len(vals) == 0:
            continue
        num = to_amount(vals)
        if num.notna().mean() < 0.7:
            continue
        num = num.dropna()
        if (num.abs() >= 1e9).mean() > 0.5:
            continue   # phone numbers / transaction ids
        word = max([p for w, p in AMOUNT_WORDS if w in heads[i]] or [0])
        if any(w in heads[i] for w in NOT_AMOUNT_WORDS):
            word -= 12
        if len(num) > 2 and (num.diff().dropna() == 1).all():
            word -= 12   # row numbers 1, 2, 3 ...
        score = (word, float(num.abs().median()))
        if best is None or score > best:
            amount, best, sure = i, score, word > 0
    named = [i for i in range(df.shape[1]) if is_received_head(df.columns[i]) and i != office]
    named.sort(key=lambda i: name_key(df.columns[i]) != "التبب المستلم")   # the exact header first
    if named and to_amount(df.iloc[:, named[0]].dropna()).notna().any():
        amount_choice = named[0]   # the header decides, even if the column moves
    if df.shape[1] > amount_choice and amount_choice != office:
        vals = to_amount(df.iloc[:, amount_choice].dropna())
        if len(vals) and vals.notna().mean() >= 0.5 and (vals.abs() >= 1e9).mean() < 0.5:
            amount, sure = amount_choice, True
            if date == amount_choice:
                date = None
    return office, amount, date, sure


def topup_columns(df, label, agents_df, usual):
    # guessed columns, with boxes to correct them. returns (office, amount, date) positions
    office, amount, date, sure = guess_topup_cols(df, agents_df, usual)
    problem = amount is None or not sure or office is None
    opts = [None] + list(range(df.shape[1]))
    sig = label + str(abs(hash("|".join(str(c) for c in df.columns))) % 10**8)

    sig += "_v3_" + "_".join(str(x) for x in (office, amount, date))

    def show(i):
        return "ماكو" if i is None else letter_of(i) + " - " + str(df.columns[i])

    with st.expander("أعمدة " + label + " (غيّرها إذا غلط)", expanded=problem):
        if problem:
            st.warning("ما متأكد من أعمدة هذا الملف، تأكد منها هنا")
        office = st.selectbox("رقم أو اسم المكتب", opts, index=opts.index(office), format_func=show, key=sig + "_o")
        amount = st.selectbox("مبلغ الرصيد", opts, index=opts.index(amount), format_func=show, key=sig + "_a")
        date = st.selectbox("التاريخ", opts, index=opts.index(date), format_func=show, key=sig + "_d")
    return office, amount, date


# the rows of "شراء" / "شوب" that were left out, per file
REMOVED = {}


def text_col(df, skip, want_rep):
    # the column of the office names (or of the reps) in a top-up file, or None
    best, best_score = None, 0
    for i in range(df.shape[1]):
        vals = df.iloc[:, i].dropna()
        if i in skip or len(vals) == 0 or letters_in(vals).mean() < 0.5:
            continue
        h = name_key(df.columns[i])
        is_rep = "مندوب" in h
        if want_rep:
            if is_rep:
                return i
            continue
        if is_rep:
            continue
        score = vals.map(name_key).nunique() / len(vals) + (3 if "اسم" in h or ("مكتب" in h and "رقم" not in h) else 0)
        if score > best_score:
            best, best_score = i, score
    return best


def topup_rows(df, cols, agents_df, label):
    # clean rows of a top-up file: key / amount / date, without total rows
    office, amount, date = cols
    is_total = pd.Series(False, index=df.index)
    for i in range(df.shape[1]):
        is_total = is_total | df.iloc[:, i].map(norm_name).isin(TOTAL_WORDS)
    out = pd.DataFrame({
        "key": df.iloc[:, office].apply(office_key) if office is not None else None,
        "amount": to_amount(df.iloc[:, amount]),
        "date": topup_dates(df.iloc[:, date]) if date is not None else pd.NaT,
    }, index=df.index)
    for c, want_rep in (("name", False), ("rep", True)):
        i = text_col(df, cols, want_rep)
        out[c] = "" if i is None else df.iloc[:, i].map(lambda x: "" if pd.isna(x) else str(x).strip())
    out["num"] = out["key"]   # the number exactly as read from the office column (used by the comparison)
    bad = pd.Series(False, index=df.index)
    for i in range(df.shape[1]):
        bad = bad | df.iloc[:, i].astype(str).str.strip().str.lower().str.contains(BAD_STATUS, regex=True)
    out["bad"] = bad
    out["shop"] = out["key"].isin({office_key(n) for n in SHOP_NUMBERS})
    for i in range(df.shape[1]):
        out["shop"] = out["shop"] | df.iloc[:, i].map(lambda x: name_key(x) == "شوب").astype(bool)
    buy = is_purchase(df) | out["shop"]
    REMOVED[label] = out[buy & ~is_total & out["amount"].notna()].copy()
    out = out[~is_total & ~buy & out["amount"].notna()].copy()
    if office is not None and len(out) > 0:
        col = df.iloc[:, office].loc[out.index]
        # is the chosen column numbers or names?
        has_letters = letters_in(col.dropna()).mean() > 0.5
        out["key"] = fill_keys_by_name(df.loc[out.index], out["key"], agents_df, label, office if has_letters else None)
    return out


def topup_in_period(rows, has_date, period, label):
    if has_date and period is not None:
        p0 = pd.Timestamp(period[0]).normalize()
        p1 = pd.Timestamp(period[1]).normalize() + pd.Timedelta(days=1)
        lost = rows[rows["date"].isna()]
        if len(lost) > 0:
            st.warning(label + ": صفوف بدون تاريخ مقروء ما انحسبت: " + str(len(lost))
                       + " (مبلغها " + "{:,.0f}".format(lost["amount"].sum()) + ")")
        rows = rows[(rows["date"] >= p0) & (rows["date"] < p1)]
    elif not has_date:
        st.warning(label + ": ماكو عمود تاريخ، انحسب الملف كله")
    n_bad = int(rows["bad"].sum())
    if n_bad:
        st.warning(label + ": أكو " + str(n_bad) + " صف حالته فاشل أو ملغي ومحسوب ضمن المجموع (مبلغه "
                   + "{:,.0f}".format(rows.loc[rows["bad"], "amount"].sum()) + ")")
    return rows


def topup_offices(rows, agents_df):
    # credit per office
    r = rows.copy()
    r["key"] = r["key"].fillna("بدون رقم")
    g = r.groupby("key")["amount"]
    out = pd.DataFrame({"عدد التحويلات": g.size(), "الرصيد المحوّل": g.sum().round(2)})
    out = out.sort_values("الرصيد المحوّل", ascending=False).reset_index().rename(columns={"key": T["office_no"]})
    names = dict(zip(agents_df["key"], agents_df[T["office_name"]]))
    reps = dict(zip(agents_df["key"], agents_df[T["rep"]]))
    out.insert(0, T["office_name"], out[T["office_no"]].map(names).fillna(T["unmatched"]))
    out.insert(2, T["rep"], out[T["office_no"]].map(reps).fillna("").astype(str))
    return out


def simple_agents(agents):
    # agents: A = office name, B = office number, C = rep
    df = pd.DataFrame({
        "key": agents.iloc[:, 1].apply(office_key),
        T["office_name"]: agents.iloc[:, 0],
        T["rep"]: agents.iloc[:, 2] if agents.shape[1] > 2 else "",
    })
    return df.dropna(subset=["key"]).drop_duplicates("key")


# ===== tab "المقارنة": company file against the offices file =====
ST_OK, ST_LESS, ST_MORE = "مطابق", "ناقص بملف المكاتب", "زايد بملف المكاتب"
ST_ONLY_REC, ST_ONLY_OFF = "لا يوجد بملف المكاتب", "لا يوجد بملف الشركة"


def same_amount(x, y):
    # 7500 and 7,500,000 are the same amount (zeros left out), whichever file has the short one
    lo, hi = sorted((abs(x), abs(y)))
    if lo == 0 or x * y < 0:
        return x == y
    return any(abs(lo * k - hi) < 0.01 for k in (1, 1000, 1000000))


def full_amounts(a, b):
    # writes the short amounts of both files in full, so the totals can be compared.
    # 1) an amount that has its pair in the other file (same office) takes the full value of the pair
    # 2) the others: x1000 if most of the pairs of that file were written short
    va, vb = a["amount"].astype(float).tolist(), b["amount"].astype(float).tolist()
    pos_a, pos_b = {}, {}
    for pos, nums in ((pos_a, a["num"]), (pos_b, b["num"])):
        for i, n in enumerate(nums):
            pos.setdefault(n, []).append(i)
    short = [0, 0]
    plain = 0
    done_a, done_b = set(), set()
    for n in pos_a:
        free = list(pos_b.get(n, []))
        for exact in (True, False):
            for i in pos_a[n]:
                if i in done_a:
                    continue
                for j in free:
                    x, y = va[i], vb[j]
                    if abs(x - y) < 0.01 if exact else same_amount(x, y):
                        if exact:
                            plain += 1
                        elif abs(x) < abs(y):
                            va[i] = y
                            short[0] += 1
                        else:
                            vb[j] = x
                            short[1] += 1
                        done_a.add(i)
                        done_b.add(j)
                        free.remove(j)
                        break
    for vals, done, n_short in ((va, done_a, short[0]), (vb, done_b, short[1])):
        if n_short > plain:
            for i, v in enumerate(vals):
                if i not in done and abs(v) < THOUSANDS_LIMIT:
                    vals[i] = v * 1000
    return a.assign(amount=va), b.assign(amount=vb)


def topup_compare(rec_p, off_p, agents_df):
    # returns (one row per office, the single amounts that have no match in the offices that differ)
    # names: from the offices file; an office that is not there takes the agents name, then the company one
    names, reps = {}, {}
    sources = [(off_p["num"], off_p["name"], off_p["rep"]),
               (agents_df["key"], agents_df[T["office_name"]], agents_df[T["rep"]]),
               (rec_p["num"], rec_p["name"], rec_p["rep"])]
    for nums, nms, rps in sources:
        for n, nm, rp in zip(nums, nms, rps):
            for box, v in ((names, nm), (reps, rp)):
                if not pd.isna(v) and str(v).strip():
                    box.setdefault(n, str(v).strip())
    # matching is ONLY by the office number: the number column of the company file against the one of the offices file
    a, b = rec_p.dropna(subset=["num"]), off_p.dropna(subset=["num"])
    a, b = full_amounts(a, b)
    ga, gb = a.groupby("num")["amount"], b.groupby("num")["amount"]
    t = pd.DataFrame({"a": ga.sum(), "b": gb.sum(), "na": ga.size(), "nb": gb.size()}).fillna(0)
    diff = (t["a"] - t["b"]).round(2)

    def state(k):
        if t.at[k, "nb"] == 0:
            return ST_ONLY_REC
        if t.at[k, "na"] == 0:
            return ST_ONLY_OFF
        return ST_OK if diff[k] == 0 else (ST_LESS if diff[k] > 0 else ST_MORE)

    keys = list(t.index)
    out = pd.DataFrame({
        T["office_no"]: keys,
        T["office_name"]: [names.get(k, "بدون اسم") for k in keys],
        T["rep"]: [reps.get(k, "") for k in keys],
        "الحالة": [state(k) for k in keys],
        "من الشركة": t["a"].round(2).values,
        "بملف المكاتب": t["b"].round(2).values,
        "الفرق": diff.values,
        "عدد حركات الشركة": t["na"].astype(int).values,
        "عدد حركات المكاتب": t["nb"].astype(int).values,
    })
    out = out.assign(_d=out["الفرق"].abs()).sort_values("_d", ascending=False, kind="stable").drop(columns="_d")

    rows = []
    for k in out.loc[out["الحالة"] != ST_OK, T["office_no"]]:
        left = [(d, v) for d, v in zip(a.loc[a["num"] == k, "date"].dt.normalize(), a.loc[a["num"] == k, "amount"])]
        right = [(d, v) for d, v in zip(b.loc[b["num"] == k, "date"].dt.normalize(), b.loc[b["num"] == k, "amount"])]
        for same_day in (True, False):   # same amount on the same day first, then same amount on any day
            for x in list(left):
                for y in right:
                    if abs(x[1] - y[1]) < 0.01 and (not same_day or x[0] == y[0]):
                        left.remove(x)
                        right.remove(y)
                        break
        for side, lst in (("بالشركة وما موجود بالمكاتب", left), ("بالمكاتب وما موجود بالشركة", right)):
            for d, v in lst:
                rows.append([k, names.get(k, "بدون اسم"), side, "" if pd.isna(d) else str(d.date()), v])
    det = pd.DataFrame(rows, columns=[T["office_no"], T["office_name"], "المبلغ موجود", "التاريخ", "المبلغ"])
    return out.reset_index(drop=True), det


def drop_purchases(rec, off):
    # a purchase marked in one file may be written as a normal row in the other one: it is taken out there too.
    # an office with only "شراء" rows in the offices file goes out of the company side completely;
    # otherwise the purchase amount goes out only if the two files agree after that
    empty = pd.DataFrame({"num": [], "amount": []})
    buy_a, buy_b = REMOVED.get(TBB_REC, empty), REMOVED.get(TBB_OFF, empty)
    changed = set()

    def take_out(df, num, amount):
        rows = df[df["num"] == num]
        one = rows.index[(rows["amount"] - amount).abs() < 0.01]
        if len(one):
            return df.drop(index=one[0])
        extra = rows.iloc[[0]].copy()   # not a row of its own: subtract it from the office
        extra["amount"] = -amount
        extra.index = [max(df.index) + 1]
        return pd.concat([df, extra])

    a_nums, b_nums = set(rec["num"].dropna()), set(off["num"].dropna())
    only = (set(buy_b["num"].dropna()) - b_nums) & a_nums
    if only:
        rec = rec[~rec["num"].isin(only)]
        changed |= only
    for side in ("rec", "off"):
        buy = buy_b if side == "rec" else buy_a
        for num, rows in buy.dropna(subset=["num"]).groupby("num"):
            mine = rec if side == "rec" else off
            other = off if side == "rec" else rec
            t_mine = mine.loc[mine["num"] == num, "amount"].sum()
            t_other = other.loc[other["num"] == num, "amount"].sum()
            total = rows["amount"].sum()
            if num in changed or t_mine == 0 or abs(t_mine - t_other) < 0.01 or abs(t_mine - total - t_other) >= 0.01:
                continue
            for v in rows["amount"]:
                mine = take_out(mine, num, v)
            if abs(mine.loc[mine["num"] == num, "amount"].sum()) < 0.01:
                mine = mine[mine["num"] != num]
            if side == "rec":
                rec = mine
            else:
                off = mine
            changed.add(num)
    return rec, off, len(changed)


def received_parts(before):
    # three numbers: the whole company file / "شراء" of the rep column / the shop. [(name, amount, rows), ...]
    empty = pd.DataFrame({"amount": [], "shop": pd.Series(dtype=bool)})
    gone, gone_off = REMOVED.get(TBB_REC, empty), REMOVED.get(TBB_OFF, empty)
    shop = gone[gone["shop"].astype(bool)]
    buy = gone_off[~gone_off["shop"].astype(bool)]   # the rep column is in the offices file
    if len(buy) == 0:
        buy = gone[~gone["shop"].astype(bool)]
    return [("الاستلام كامل (عقيل)", float(before["amount"].sum() + gone["amount"].sum()), len(before) + len(gone)),
            ("الشراء (من عمود المندوب)", float(buy["amount"].sum()), len(buy)),
            ("الشوب", float(shop["amount"].sum()), len(shop))]


def show_parts(parts):
    st.subheader("الاستلام والشراء والشوب")
    for box, (nm, v, n) in zip(st.columns(len(parts)), parts):
        box.metric(nm, "{:,.0f}".format(v))
        box.caption(str(n) + " سطر")


def compare_page(ctx):
    st.title("المقارنة")
    rec, off = ctx.get("rec_all"), ctx.get("off_all")
    if rec is None or off is None or ctx.get("rec") is None or ctx.get("off") is None:
        st.info("ارفع بالتبويب الأول ملف الوكلاء و" + TBB_REC + " و" + TBB_OFF + " حتى تطلع المقارنة")
        return
    if ctx["parts"]:
        show_parts(ctx["parts"])
        st.divider()
    st.caption("المطابقة برقم المكتب فقط. " + " | ".join(
        nm + ": الرقم من عمود " + letter_of(c[0]) + " والمبلغ من عمود " + letter_of(c[1])
        for nm, c in ctx["cols"].items() if c[0] is not None and c[1] is not None))
    if ctx["sample"] is not None:
        head, vals = ctx["sample"]
        st.caption("عمود المبلغ بملف المكاتب اسمه: " + head + " | أول أرقامه: " + " ، ".join(vals))
        if not is_received_head(head):
            st.error("عمود المبلغ بملف المكاتب مو (التبب المستلم). تأكد من الشيت ومن العمود بالتبويب الأول")
    scope = st.radio("المقارنة على", ["الملفين كاملين", "الفترة المختارة بس"], horizontal=True, key="cmp_scope")
    if scope == "الفترة المختارة بس":
        rec, off = ctx["rec"], ctx["off"]
        st.caption("الفترة: " + (ctx["period"] or "-"))
    n_both = ctx["both"]
    out_txt = []
    for label in (TBB_REC, TBB_OFF):
        gone = REMOVED.get(label)
        if gone is not None and len(gone):
            out_txt.append(label + " " + str(len(gone)) + " سطر مبلغها " + "{:,.0f}".format(gone["amount"].sum()))
    if out_txt:
        st.caption("شراء وشوب ما محسوبة: " + " | ".join(out_txt))
    if n_both:
        st.caption("وانشال مقابلها من الملف الثاني: " + str(n_both) + " مكتب")
    n_rec, n_off = set(rec["num"].dropna()), set(off["num"].dropna())
    st.info("أرقام ملف الشركة: " + str(len(n_rec)) + " | أرقام ملف المكاتب: " + str(len(n_off))
            + " | أرقام مشتركة بين الملفين: " + str(len(n_rec & n_off)))
    if n_rec and n_off and not n_rec & n_off:
        st.error("ماكو ولا رقم مشترك بين الملفين، يعني عمود الرقم مختار غلط. صححه من (أعمدة...) بالتبويب الأول. "
                 "مثال من ملف الشركة: " + " ، ".join(sorted(n_rec)[:3])
                 + " | مثال من ملف المكاتب: " + " ، ".join(sorted(n_off)[:3]))
        return
    for label, df in ((TBB_REC, rec), (TBB_OFF, off)):
        lost = df[df["num"].isna()]
        if len(lost):
            st.warning(label + ": صفوف بدون رقم مكتب وما دخلت بالمقارنة: " + str(len(lost))
                       + " (مبلغها " + "{:,.0f}".format(lost["amount"].sum()) + ")")
    table, det = topup_compare(rec, off, ctx["agents"])
    if len(table) == 0:
        st.info("ماكو أرقام مكاتب بالملفين")
        return
    bad = table[table["الحالة"] != ST_OK].reset_index(drop=True)
    m = st.columns(5)
    m[0].metric("مكاتب مطابقة", len(table) - len(bad))
    m[1].metric("مكاتب بيها اختلاف", len(bad))
    m[2].metric("مجموع الشركة", "{:,.0f}".format(table["من الشركة"].sum()))
    m[3].metric("مجموع المكاتب", "{:,.0f}".format(table["بملف المكاتب"].sum()))
    m[4].metric("الفرق", "{:,.0f}".format(table["الفرق"].sum()))
    if len(bad) == 0:
        st.success("كل المكاتب مطابقة")
    else:
        st.info(" | ".join(k + ": " + str(v) for k, v in bad["الحالة"].value_counts().items()))
    view = st.radio("العرض", ["الاختلافات فقط", "كل المكاتب"], horizontal=True, key="cmp_view")
    shown = bad if view == "الاختلافات فقط" else table
    if len(shown):
        show_table(shown, commas=True, name="comparison")
    if len(det):
        st.subheader("وين الاختلاف بالضبط")
        st.caption("المبالغ اللي ما إلها مثيل بالملف الثاني")
        show_table(det, commas=True, name="comparison_details")
    extras = [("كل المكاتب", table)] + ([("تفصيل المبالغ", det)] if len(det) else [])
    excel_button("تحميل المقارنة (إكسل)", format_excel(bad, extras, first_name="الاختلافات", commas=True), "المقارنة.xlsx", "dl_cmp")


# ===== tab "حسابات المندوبين": money =====
# default prices (dinar). they are changed on the page and saved in rep_prices.json
P_FREE, P_FREE_NET, P_NOB = "خط بدون تبب (ريد ويوز)", "نت بدون تبب", "بدون b"
P_MONTH, P_ROUTER, P_MIFI, P_BLANK = "نت شهري", "راوتر", "ماي فاي", "بلانك"
MULTS = (10, 15, 30)
MULT_PRICE = {10: 7000, 15: 7500, 30: 16000}


def p_line(m):
    return "خط رصيد " + str(m) + " (ريد ويوز)"


def p_net(m):
    return "نت رصيد " + str(m)


DEFAULT_PRICES = {P_FREE: 2000, P_FREE_NET: 2000, P_NOB: 0}
DEFAULT_PRICES.update({p_line(m): MULT_PRICE[m] for m in MULTS})
DEFAULT_PRICES.update({p_net(m): MULT_PRICE[m] for m in MULTS})
DEFAULT_PRICES.update({P_MONTH: 36000, P_ROUTER: 129000, P_MIFI: 65000, P_BLANK: 4500})
try:
    REP_PRICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rep_prices.json")
except NameError:
    REP_PRICES_FILE = "rep_prices.json"

# column -> (how its header is recognised, usual position when the header is not found)
ACC_COLS = {
    "num": (lambda h: "رقم" in h and "مكتب" in h, 0),
    "red": (lambda h: "ريد" in h.split(), 3),
    "use": (lambda h: "يوز" in h.split(), 4),
    "net": (lambda h: "شهري" not in h and ("نت" in h.split() or "فارغ" in h.replace(" ", "")), 5),
    "note": (lambda h: "ملاحظ" in h or "ملاحض" in h, 6),
    "all": (lambda h: "تبب" in h and "كلي" in h, 7),
    "recv": (is_received_head, 8),
    "month": (lambda h: "شهري" in h, 15),
    "router": (lambda h: "راوتر" in h, 16),
    "mifi": (lambda h: "ماي" in h and "فاي" in h, 17),
    "blank": (lambda h: "بلانك" in h, 18),
}
PAID_WORDS = ("مسدد", "تسديد", "سدد", "واصل", "مدفوع", "دفع")


def formula_mults(formula, row, cols):
    # how much every column is multiplied by in a formula like =(D2+E2)*15+(F2)*10.
    # cols = {name: column letter}. returns {name: number} or None if it is not that kind of formula
    f = str(formula).lstrip("=").replace("$", "").replace(" ", "").upper()

    def cells(m):
        a, b = ord(m.group(1)) - 65, ord(m.group(3)) - 65
        return "(" + "+".join(chr(65 + i) + m.group(2) for i in range(a, b + 1)) + ")"

    f = re.sub(r"SUM\(([A-Z])(\d+):([A-Z])\2\)", cells, f)
    if not re.fullmatch(r"[A-Z0-9+\-*/().]+", f):
        return None
    used = set(re.findall(r"[A-Z]+\d+", f))
    try:
        tree = ast.parse(f, mode="eval").body
    except SyntaxError:
        return None

    def run(node, vals):
        if isinstance(node, ast.Constant):
            return float(node.value)
        if isinstance(node, ast.Name):
            return vals.get(node.id, 0.0)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            v = run(node.operand, vals)
            return -v if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.BinOp):
            a, b = run(node.left, vals), run(node.right, vals)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
        raise ValueError

    names = {k: c + str(row) for k, c in cols.items()}
    if used - set(names.values()):
        return None
    try:
        zero = run(tree, {})
        out = {k: run(tree, {n: 1.0}) - zero for k, n in names.items()}
        both = run(tree, {n: 1.0 for n in names.values()}) - zero
    except (ValueError, ZeroDivisionError):
        return None
    if abs(both - sum(out.values())) > 0.001:
        return None
    return out


def guess_mults(line, net, total):
    # no formula: which of 10 / 15 / 30 gives the written total. None if none or more than one fits
    if line and net:
        fits = [(a, b) for a in MULTS for b in MULTS if abs(line * a + net * b - total) < 0.01]
    elif line:
        fits = [(a, a) for a in MULTS if abs(line * a - total) < 0.01]
    else:
        fits = [(b, b) for b in MULTS if abs(net * b - total) < 0.01]
    return fits[0] if len(fits) == 1 else None


@st.cache_data(show_spinner=T["loading"], max_entries=4)
def read_accounts(raw, sheet):
    # reads the offices file with its formulas. returns (rows, headers, where, first row number)
    import openpyxl
    from openpyxl.utils import get_column_letter
    ws_f = openpyxl.load_workbook(BytesIO(raw))[sheet]
    ws_v = openpyxl.load_workbook(BytesIO(raw), data_only=True)[sheet]
    head_row = 1
    for r in range(1, min(ws_v.max_row, 16) + 1):
        if any(ACC_COLS["all"][0](name_key(c.value)) or is_received_head(c.value) for c in ws_v[r] if c.value):
            head_row = r
            break
    heads = [c.value for c in ws_v[head_row]]
    keys = [name_key(h) for h in heads]
    where, by_place = {}, []
    for k, (test, pos) in ACC_COLS.items():
        hit = [i for i, h in enumerate(keys) if h and test(h)]
        if hit:
            where[k] = hit[0]
        elif pos < len(heads) and not keys[pos]:
            where[k] = pos   # no header there: the usual column
            by_place.append(k)
    rows = []
    n_cols = len(heads)
    letters = {k: get_column_letter(where[k] + 1) for k in ("red", "use", "net") if k in where}
    for r in range(head_row + 1, ws_v.max_row + 1):
        vals = [ws_v.cell(r, c + 1).value for c in range(n_cols)]
        if all(v is None or str(v).strip() == "" for v in vals):
            continue
        f = ws_f.cell(r, where["all"] + 1).value if "all" in where else None
        f = getattr(f, "text", f)
        mults = formula_mults(f, r, letters) if isinstance(f, str) and f.startswith("=") else None
        rows.append((r, vals, mults))
    return rows, ["" if h is None else str(h).strip() for h in heads], where


def load_rep_prices():
    try:
        with open(REP_PRICES_FILE, "r", encoding="utf-8") as f:
            return {str(k): float(v) for k, v in json.load(f).items()}
    except Exception:
        return {}


def add_company_purchases(acc, gone, agents_df):
    # rows with "شراء" in the rep column of the company file (شراء / شراء\\حسن): on the account of the office.
    # the rep is the name written next to "شراء", or the rep of the office.
    # an office that has them in both files is counted from the company file only.
    # returns (accounts, rows, amount, offices whose two files differ, offices that are in no other file)
    if gone is None or len(gone) == 0 or not (~gone["shop"].astype(bool)).any():
        return acc, 0, 0.0, [], []
    buys = gone[~gone["shop"].astype(bool)]
    acc = acc.copy()
    keys = [a or name_key(b) for a, b in zip(acc[T["office_no"]], acc[T["office_name"]])]
    name_of, rep_of, reps = {}, {}, {}
    for k, nm, who in zip(keys, acc[T["office_name"]], acc["المندوب"]):
        name_of.setdefault(k, nm)
        if who and who != REP_NONE:
            rep_of.setdefault(k, who)
            reps.setdefault(name_key(who), who)
    for k, nm, who in zip(agents_df["key"], agents_df[T["office_name"]], agents_df[T["rep"]]):
        name_of.setdefault(k, "" if pd.isna(nm) else str(nm).strip())
        who = "" if pd.isna(who) else str(who).strip()
        if who and "شرا" not in name_key(who):
            who = reps.setdefault(name_key(who), who)
            rep_of.setdefault(k, who)
    offices = NameMatcher(pd.DataFrame({"key": list(name_of), T["office_name"]: list(name_of.values())}))

    def without_buy(x):
        return re.sub(r"\s+", " ", re.sub(r"شرا[ءئ]*|[\\\\/|\-]", " ", str(x or ""))).strip()

    rows, total, new = [], {}, []
    for r in buys.to_dict("records"):
        written = without_buy(r["name"])
        key = r["key"] if isinstance(r["key"], str) and r["key"] else offices.find(written)[0]
        key = key or name_key(written)
        who = without_buy(r["rep"])
        who = reps.get(name_key(who), who) or rep_of.get(key, REP_NONE)
        name = name_of.get(key) or written or T["unmatched"]
        if key not in name_of and name not in new:
            new.append(name)
        row = {c: 0.0 if pd.api.types.is_numeric_dtype(acc[c]) else "" for c in acc.columns}
        row.update({"المندوب": who, T["office_no"]: key if key.isdigit() else "", T["office_name"]: name, BUY: float(r["amount"])})
        rows.append(row)
        total[key] = total.get(key, 0) + float(r["amount"])
    diff = []
    for n, k in zip(acc.index, keys):
        if k in total and acc.at[n, BUY]:
            if abs(acc.loc[[x == k for x in keys], BUY].sum() - total[k]) >= 1 and name_of[k] not in diff:
                diff.append(name_of[k])
    acc.loc[[k in total for k in keys], BUY] = 0.0
    out = pd.concat([acc, pd.DataFrame(rows, columns=acc.columns)], ignore_index=True)
    return out, len(rows), sum(total.values()), diff, new


def is_b_note(note):
    # "بدون b" / "بدون تبب b" / "بدون تببB": the b is written in English
    nk = name_key(note)
    return "بدون" in nk and (re.search(r"(?<![a-z])b(?![a-z])", nk) is not None
                             or re.search(r"بدون\s*(?:بي|ب)(?:\s|$)", nk) is not None)


def account_rows(rows, heads, where, paid_cols, paid_k, agents_df, shop_rep=False, shop_out=None):
    # shop_rep: an office whose rep is "شوب" is counted like the others, only the shop itself is left out.
    # shop_out: a list that takes the received top-up of every shop row that was left out
    # one line per row of the offices file: counts + which price every count takes.
    # returns (table, rows to check, number of left out purchase / shop rows)
    def num(vals, k):
        i = where.get(k) if isinstance(k, str) else k
        v = to_amount(pd.Series([vals[i]])).iloc[0] if i is not None and vals[i] is not None else 0
        return 0.0 if pd.isna(v) else float(v)

    skip = set(where.values()) | set(paid_cols)
    name_i = next((i for i, h in enumerate(heads) if i not in skip and "مندوب" not in name_key(h)
                   and ("اسم" in name_key(h) or "مكتب" in name_key(h))), None)
    rep_i = next((i for i, h in enumerate(heads) if "مندوب" in name_key(h)), None)
    shops = {office_key(n) for n in SHOP_NUMBERS}
    out, check, left = [], [], 0
    first = {}
    for r, vals, mults in rows:
        def txt(i):
            return "" if i is None or vals[i] is None else str(vals[i]).strip()

        key = office_key(vals[where["num"]]) if "num" in where else None
        name, who = txt(name_i), txt(rep_i)
        if not key and not name and not who:
            continue   # a line of sums or an empty line
        if any(norm_name(v) in TOTAL_WORDS for v in vals if isinstance(v, str)):
            continue
        by_rep = name_key(who) == "شوب" and not (shop_rep and (key or name))
        if key in shops or name_key(name) == "شوب" or by_rep:
            left += 1
            if shop_out is not None:
                amount = num(vals, "recv")
                shop_out.append(amount * (1000 if abs(amount) < THOUSANDS_LIMIT else 1))
            continue
        if re.search(r"شرا[ءئ]|شرا$", name_key(who)):
            amount = num(vals, "recv")
            amount *= 1000 if abs(amount) < THOUSANDS_LIMIT else 1   # 7000 is written for 7,000,000
            paid = sum(num(vals, i) for i in paid_cols) * (1000 if paid_k else 1)
            out.append([r, None, key or "", name, "", 0, 0, 0, 0, 0, 0, 0, "", "", "", paid, amount, 0.0, 0.0])
            why = [] if amount else ["شراء بدون مبلغ بعمود التبب المستلم"]
            if any(num(vals, k) for k in ("red", "use", "net", "month", "router", "mifi", "blank")):
                why.append("سطر شراء بيه خطوط أو أجهزة وما انحسبت")
            if why:
                check.append([r, name, who, txt(where.get("note")), " + ".join(why)])
            continue
        who = first.setdefault(name_key(who), who) or REP_NONE
        red, use, net = num(vals, "red"), num(vals, "use"), num(vals, "net")
        total = num(vals, "all")
        whole = total
        if not whole and mults:
            whole = red * mults["red"] + use * mults["use"] + net * mults.get("net", 0)
        whole *= 1000 if abs(whole) < THOUSANDS_LIMIT else 1   # 7000 is written for 7,000,000
        got_top = num(vals, "recv")
        got_top *= 1000 if abs(got_top) < THOUSANDS_LIMIT else 1
        note = txt(where.get("note"))
        nk = name_key(note)
        why = ""
        pr = pu = pn = ""
        if red or use or net:
            if is_b_note(nk):
                pr = pu = pn = P_NOB
            elif "بدون" in nk and "تبب" in nk:
                pr = pu = P_FREE
                pn = P_FREE_NET
            else:
                if "تبب" not in nk:
                    why = "الملاحظة مو معروفة" if nk else "ماكو ملاحظة"
                m = mults
                if m is None:
                    g = guess_mults(red + use, net, total) if total else None
                    m = {"red": g[0], "use": g[0], "net": g[1]} if g else {}
                got = {}
                for k, n, namer in (("red", red, p_line), ("use", use, p_line), ("net", net, p_net)):
                    x = m.get(k)
                    if n and x is not None and round(x) in MULTS and abs(x - round(x)) < 0.001:
                        got[k] = namer(int(round(x)))
                    elif n:
                        why = (why + " + " if why else "") + "ما عرفت سعر " + {"red": "الريد", "use": "اليوز", "net": "النت"}[k]
                pr, pu, pn = got.get("red", ""), got.get("use", ""), got.get("net", "")
        paid = sum(num(vals, i) for i in paid_cols) * (1000 if paid_k else 1)
        out.append([r, who, key or "", name, note, red, use, net, num(vals, "month"), num(vals, "router"),
                    num(vals, "mifi"), num(vals, "blank"), pr if red else "", pu if use else "", pn if net else "", paid, 0.0, whole, got_top])
        if why:
            check.append([r, name, who, note, why])
    cols = ["سطر", "المندوب", T["office_no"], T["office_name"], "الملاحظة", "ريد", "يوز", "نت", P_MONTH, P_ROUTER,
            P_MIFI, P_BLANK, "_r", "_u", "_n", "المسدد", BUY, "_all", "_recv"]
    # a purchase belongs to the rep of the same office: from its other rows, then from the agents file
    rep_of = {}
    for row in out:
        if row[1] and row[1] != REP_NONE:
            rep_of.setdefault(row[2] or name_key(row[3]), row[1])
    for k, who in zip(agents_df["key"], agents_df[T["rep"]]):
        if not pd.isna(who) and str(who).strip() and "شرا" not in name_key(who):
            rep_of.setdefault(k, first.get(name_key(who), str(who).strip()))
    for row in out:
        if row[1] is None:
            row[1] = rep_of.get(row[2] or name_key(row[3]), REP_NONE)
    return (pd.DataFrame(out, columns=cols),
            pd.DataFrame(check, columns=["سطر الإكسل", T["office_name"], "المندوب", "الملاحظة", "السبب"]), left)


LINE, NET = "ريد ويوز", "نت"
ITEMS = (P_MONTH, P_ROUTER, P_MIFI, P_BLANK)
KINDS = (LINE, NET) + ITEMS
BUY = "تبب شراء"   # rows with "شراء" in the rep column: their received credit goes on the account of the office
ITEM, COUNT, PRICE, AMOUNT = "الصنف", "العدد", "السعر", "المبلغ"
try:
    ITEM_PRICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "item_prices.json")
except NameError:
    ITEM_PRICES_FILE = "item_prices.json"


DUE = "الباقي بذمة المكتب"


def office_keys(table):
    return pd.Series([a or name_key(b) for a, b in zip(table[T["office_no"]], table[T["office_name"]])], index=table.index, dtype=object)


def account_table(acc, prices, own):
    # one table for everything: first the lines and net of every office, under them monthly / router / mifi / blank.
    # every row has its own price. own = prices changed by hand {id: price}; the others take the general price
    top, low, last, seen = [], [], [], {}
    for r in acc.to_dict("records"):
        parts = {}
        for c, k in (("ريد", "_r"), ("يوز", "_u")):
            if r[c]:
                parts[(LINE, r[k])] = parts.get((LINE, r[k]), 0) + r[c]
        if r["نت"]:
            parts[(NET, r["_n"])] = r["نت"]
        parts.update({(it, it): r[it] for it in ITEMS if r[it]})
        if r[BUY]:
            parts[(BUY, "")] = 1
        if not parts and r["المسدد"]:
            parts[(LINE, "")] = 0   # paid without taking anything
        first = True
        for (it, kind), n in parts.items():
            base = (r[T["office_no"]] or name_key(r[T["office_name"]])) + "|" + it
            seen[base] = seen.get(base, 0) + 1
            key = base + "|" + str(seen[base])
            general = float(r[BUY]) if it == BUY else float(prices.get(kind, 0)) if kind else 0.0
            price = float(own.get(key, general))
            row = [key, kind, general, r["المندوب"], r[T["office_no"]], r[T["office_name"]],
                   r["الملاحظة"] if it in (LINE, NET) else "", it, n, price, n * price, r["المسدد"] if first else 0.0]
            first = False
            (last if it == BUY else low if it in ITEMS else top).append(row)
    out = pd.DataFrame(top + low + last, columns=["_id", "_k", "_g", "المندوب", T["office_no"], T["office_name"],
                                            "الملاحظة", ITEM, COUNT, PRICE, AMOUNT, "المسدد"])
    # what is still on the office: all its rows - all it paid. written once, on its first row, so nothing is counted twice
    keys = office_keys(out)
    left = (out[AMOUNT] - out["المسدد"]).groupby(keys).transform("sum")
    out[DUE] = left.where(~keys.duplicated())
    return out


COM = "العمولات"
REP_SUMS = list(KINDS) + [BUY, "المجموع", "المسدد", "الباقي"]


def money_by_rep(table, acc):
    g = table.groupby("المندوب")
    counts = table.pivot_table(index="المندوب", columns=ITEM, values=COUNT, aggfunc="sum", fill_value=0)
    out = counts.reindex(columns=list(KINDS), fill_value=0).astype(float)
    out.columns.name = None
    out.insert(0, "عدد المكاتب", acc.groupby("المندوب")[T["office_name"]].nunique().reindex(out.index))
    out[BUY] = table[table[ITEM] == BUY].groupby("المندوب")[AMOUNT].sum().reindex(out.index).fillna(0.0).astype(float)
    out["المجموع"] = g[AMOUNT].sum()
    out["المسدد"] = g["المسدد"].sum()
    out["الباقي"] = out["المجموع"] - out["المسدد"]
    return out.sort_values("المجموع", ascending=False).reset_index()


def excel_text(x):
    # text that Excel accepts: no control characters, and never read as a formula
    if not isinstance(x, str):
        return x
    x = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", x)
    return "'" + x if x.startswith("=") else x


def save_with_results(wb, results):
    # saves the workbook and writes the ready result next to every formula (results = {cell: value} per sheet)
    raw, out = BytesIO(), BytesIO()
    wb.save(raw)
    files = {"xl/worksheets/sheet" + str(i + 1) + ".xml": v for i, v in enumerate(results)}
    with zipfile.ZipFile(raw) as zi, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.namelist():
            data = zi.read(item)
            if item in files:
                vals = files[item]
                data = re.sub(
                    r'(<c r="([A-Z]+\d+)"[^>]*><f>[^<]*</f>)(?:<v\s*/>|<v></v>)',
                    lambda m: m.group(1) + "<v>" + repr(float(vals.get(m.group(2), 0))) + "</v>",
                    data.decode("utf-8")).encode("utf-8")
            zo.writestr(item, data)
    return out.getvalue()


@st.cache_data(show_spinner=False, max_entries=8)
def accounts_excel(table, reps, prices):
    # Excel with live formulas. "الأسعار": general prices. "المكاتب": one table with everything,
    # a price typed over there changes that row only
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as L
    wb = openpyxl.Workbook()
    ws_r, ws_a, ws_p = wb.active, wb.create_sheet("المكاتب"), wb.create_sheet("الأسعار")
    ws_r.title = "المندوبين"
    val_r, val_a = {}, {}   # results of the formulas, so any viewer shows them
    names = list(prices)
    ws_p.append([ITEM, PRICE])
    for k in names:
        ws_p.append([k, prices[k]])
    cell_of = {k: "'الأسعار'!$B$" + str(i + 2) for i, k in enumerate(names)}

    heads = ["المندوب", T["office_no"], T["office_name"], "الملاحظة", ITEM, COUNT, PRICE, AMOUNT, "المسدد", DUE]
    col = {h: L(i + 1) for i, h in enumerate(heads)}
    ws_a.append(heads)
    keys = office_keys(table)
    for n, row in enumerate(table.to_dict("records"), start=2):
        n_ = str(n)
        ws_a.append([excel_text(row[h]) for h in heads[:-1]])
        if pd.notna(row[DUE]):
            # every row of this office, wherever it is in the table
            mine = [str(k + 2) for k in range(len(table)) if keys.iat[k] == keys.iat[n - 2]]
            ws_a[col[DUE] + n_] = "=" + "+".join(col[AMOUNT] + k + "-" + col["المسدد"] + k for k in mine)
            val_a[col[DUE] + n_] = row[DUE]
        if row["_k"] in cell_of and row[PRICE] == row["_g"]:
            ws_a[col[PRICE] + n_] = "=" + cell_of[row["_k"]]
            val_a[col[PRICE] + n_] = row[PRICE]
        ws_a[col[AMOUNT] + n_] = "=" + col[COUNT] + n_ + "*" + col[PRICE] + n_
        val_a[col[AMOUNT] + n_] = row[AMOUNT]
    last = len(table) + 1

    r_heads = ["المندوب", "عدد المكاتب"] + REP_SUMS
    rc = {h: L(i + 1) for i, h in enumerate(r_heads)}
    ws_r.append(r_heads)
    recs = reps.to_dict("records")

    def area(h):
        return "'المكاتب'!$" + col[h] + "$2:$" + col[h] + "$" + str(last)

    for n, row in enumerate(recs, start=2):
        n_ = str(n)
        ws_r.append([excel_text(row[h]) for h in r_heads])
        for h in list(KINDS) + [BUY]:
            ws_r[rc[h] + n_] = ("=SUMIFS(" + area(AMOUNT if h == BUY else COUNT) + "," + area("المندوب") + ",$A" + n_ + ","
                                + area(ITEM) + "," + rc[h] + "$1)")
        for h, src in (("المجموع", AMOUNT), ("المسدد", "المسدد")):
            ws_r[rc[h] + n_] = "=SUMIFS(" + area(src) + "," + area("المندوب") + ",$A" + n_ + ")"
        ws_r[rc["الباقي"] + n_] = "=" + rc["المجموع"] + n_ + "-" + rc["المسدد"] + n_
        for h in REP_SUMS:
            val_r[rc[h] + n_] = row[h]
    end = len(recs) + 2
    ws_r["A" + str(end)] = "المجموع"
    for h in r_heads[1:]:
        ws_r[rc[h] + str(end)] = "=SUM(" + rc[h] + "2:" + rc[h] + str(end - 1) + ")"
        val_r[rc[h] + str(end)] = reps[h].sum()
    ws_a.auto_filter.ref = "A1:" + L(len(heads)) + str(last)

    thin = Side(style="thin", color="000000")
    for ws in (ws_r, ws_a, ws_p):
        ws.sheet_view.rightToLeft = True
        for line in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=ws.max_column):
            for c in line:
                top = c.row == 1
                c.font = Font(size=FONT_SIZE, bold=top or (ws is ws_r and c.row == end))
                c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
                can_change = not top and (ws is ws_p or (ws is ws_a and c.column_letter == col[PRICE]))
                color = YELLOW if c.column == 1 or can_change else GRAY_HEADER if top else GRAY_BODY
                c.fill = PatternFill("solid", start_color=color, end_color=color)
                if not top:
                    c.number_format = "#,##0"
        for i in range(1, ws.max_column + 1):
            ws.column_dimensions[L(i)].width = 32 if ws is ws_p and i == 1 else 20
        ws.freeze_panes = "B2"
    wb.calculation.fullCalcOnLoad = True
    return save_with_results(wb, [val_r, val_a, {}])


def excel_button(label, data, file_name, key, big=False):
    # the page is not run again by the click, so the file is still there when the browser asks for it
    kind = "primary" if big else "secondary"
    try:
        st.download_button(label, data=data, file_name=file_name, mime=XLSX_MIME, key=key, type=kind, on_click="ignore")
    except Exception:   # older streamlit
        st.download_button(label, data=data, file_name=file_name, mime=XLSX_MIME, key=key)


def item_prices():
    # prices changed by hand for one office: kept for the session and in a file
    if "item_own" not in st.session_state:
        try:
            with open(ITEM_PRICES_FILE, "r", encoding="utf-8") as f:
                st.session_state["item_own"] = {str(k): float(v) for k, v in json.load(f).items()}
        except Exception:
            st.session_state["item_own"] = {}
    return st.session_state["item_own"]


def take_item_edits(slot="item_shown"):
    # reads what was typed in the big table before anything is calculated
    own = item_prices()
    key_now, ids = st.session_state.get(slot, ("", []))
    edits = (st.session_state.get(key_now) or {}).get("edited_rows", {}) if key_now else {}
    changed = False
    for pos, vals in edits.items():
        if PRICE in vals and int(pos) < len(ids):
            (key, general), v = ids[int(pos)], vals[PRICE]
            if v is None or float(v) == general:
                changed |= own.pop(key, None) is not None   # empty = back to the general price
            elif own.get(key) != float(v):
                own[key] = float(v)
                changed = True
    if changed:
        try:
            with open(ITEM_PRICES_FILE, "w", encoding="utf-8") as f:
                json.dump(own, f, ensure_ascii=False)
        except OSError:
            pass
    return own


def money_page(ctx, com_tab):
    # accounts here; the commissions are drawn in com_tab
    top_box = st.container()   # the download button is the first thing on the page
    raw, sheet = ctx["off_raw"], PICKED.get(TBB_OFF)
    if raw is None or ctx["agents"] is None:
        st.info("ارفع بالتبويب الأول ملف الوكلاء و" + TBB_OFF + " حتى تطلع الحسابات")
        return
    if detect_kind(raw) != "xlsx":
        st.error("احفظ ملف المكاتب بصيغة xlsx حتى أكدر أقرا المعادلات مال التبب الكلي")
        return
    rows, heads, where = read_accounts(raw, sheet)
    need = {"red": "ريد", "use": "يوز", "note": "ملاحظات", "all": "التبب الكلي"}
    miss = [v for k, v in need.items() if k not in where]
    if miss:
        st.error("ما لقيت هذي الأعمدة بملف المكاتب: " + " ، ".join(miss))
        return
    lost = [v for k, v in (("net", "نت"), ("month", P_MONTH), ("router", P_ROUTER), ("mifi", P_MIFI), ("blank", P_BLANK))
            if k not in where]
    if lost:
        st.warning("أعمدة ما لقيتها وانحسبت صفر: " + " ، ".join(lost))

    st.subheader("الأسعار")
    if "rep_prices" not in st.session_state:
        st.session_state["rep_prices"] = {k: load_rep_prices().get(k, float(v)) for k, v in DEFAULT_PRICES.items()}
    start = st.session_state["rep_prices"]
    edited = st.data_editor(
        pd.DataFrame({"الصنف": list(start), "السعر": [float(v) for v in start.values()]}),
        hide_index=True, disabled=["الصنف"], key="rep_prices_edit",
        column_config={"السعر": st.column_config.NumberColumn(min_value=0, step=250, format="%d")})
    prices = {k: 0.0 if pd.isna(v) else float(v) for k, v in zip(edited["الصنف"], edited["السعر"])}
    if prices != {k: load_rep_prices().get(k, float(v)) for k, v in DEFAULT_PRICES.items()}:
        try:
            with open(REP_PRICES_FILE, "w", encoding="utf-8") as f:
                json.dump(prices, f, ensure_ascii=False)
        except OSError:
            st.caption("ما كدرت أحفظ الأسعار على السيرفر، تبقى للجلسة الحالية بس")

    opts = [i for i in range(len(heads)) if i not in where.values()]
    guess = [i for i in opts if any(w in name_key(heads[i]) for w in PAID_WORDS) and "باقي" not in name_key(heads[i])]
    sig = str(abs(hash("|".join(heads))) % 10**8)
    paid_cols = st.multiselect("عمود المبلغ المسدد", opts, default=guess, key="paid_" + sig,
                               format_func=lambda i: letter_of(i) + " - " + (heads[i] or "بدون عنوان"))
    paid_k = False
    if paid_cols:
        seen = to_amount(pd.Series([v[i] for _, v, _ in rows for i in paid_cols if v[i] is not None], dtype=object)).dropna()
        seen = seen[seen != 0]
        short = len(seen) > 0 and seen.median() < 10000
        paid_k = st.checkbox("المسدد مكتوب بالآلاف (3000 = 3,000,000)", value=short, key="paid_k_" + sig + str(paid_cols))
    else:
        st.warning("ما لقيت عمود المسدد لوحدي، اختاره من فوك حتى يطلع الباقي")

    acc, check, left = account_rows(rows, heads, where, paid_cols, paid_k, ctx["agents"])
    acc, buy_n, buy_sum, buy_diff, buy_new = add_company_purchases(acc, REMOVED.get(TBB_REC), ctx["agents"])
    if len(acc) == 0:
        st.info("ماكو سطور بيها مكاتب بهذا الشيت")
        return
    table = account_table(acc, prices, take_item_edits())
    ctx["money"] = table
    cards, info, reps_box, offices = st.container(), st.container(), st.container(), st.container()

    with com_tab:
        # commissions: their own table, apart from the accounts
        st.divider()
        st.header("2. جدول العمولات")
        st.subheader("عمولات المكاتب")
        settle_box = st.container()
        lines = office_lines(acc)
        rows, shared = NO_BUNDLES, set()
        if ctx["bundle_rows"] is None:
            settle_box.info("ارفع تقرير الباقات بالتبويب الأول حتى تنحسب العمولات")
        else:
            rows = ctx["bundle_rows"].reset_index(drop=True)
            rows["kind"], shared = bundle_kinds(rows, lines)
        counted = table.assign(_n=table[COUNT].where(table[ITEM].isin([LINE, NET]), 0))
        base = office_base(counted, "حساب المكتب", AMOUNT, {"عدد الخطوط": "_n", "المسدد": "المسدد"})
        known = set(ctx["agents"]["key"])
        added = [k for k in rows["key"].unique() if k not in base.index and k in known]
        if added:
            base = add_offices(base, added, ctx["agents"])
        st.markdown("**أسعار العمولات**")
        st.caption("عمولة الباقة الواحدة حسب نوع الخط. الخانة الفارغة تنحسب صفر")
        rates = rates_editor(KIND_COLS + [K_NONE], DEFAULT_RATES, "rates", "rates_edit")
        cats, free = commission_setup(rows, dict(zip(base.index, base[T["office_name"]])))
        ctx["com"] = {"rows": rows, "cats": cats, "free": free, "lines": lines, "rates": rates}
        res = settlement(base, rows, rates, cats, free, lines, "حساب المكتب")
        ctx["rep_out"] = res["out"]
        with settle_box:
            settle_view(res, "rep_settle_who", "reps_commissions_table")
            if added:
                st.info("مكاتب من ملف الوكلاء مسوية باقات وما مستلمة خطوط بملف المكاتب، انضافت للقائمة: " + str(len(added))
                        + ". نوع خطها غير معروف، فعمولتها من عمود (" + K_NONE + ") بجدول الأسعار")
            names = [base.at[k, T["office_name"]] for k in shared if k in base.index]
            if names:
                st.warning("مكاتب نفس نوع الخط عدها قسم مع وقسم بدون. تقرير الباقات ما يبين الباقة على يا خط، "
                           "فتقسمت حسب عدد خطوط كل قسم: " + " ، ".join(names[:15]))
        out = res["out"]
        by_rep = out.groupby("المندوب")[["عدد الخطوط", "حساب المكتب", "عدد الباقات", COM, "المسدد", "الصافي", FINE_N]].sum()
        with settle_box:
            st.markdown("**المجموع لكل مندوب**")
            show_table(by_rep.sort_values(COM, ascending=False).reset_index(), commas=True, name="reps_commissions_total")
        com_down = st.container()
        by_bundle_view(res, "reps_by_bundle")

    reps = money_by_rep(table, acc)
    for box, c in zip(cards.columns(3), ("المجموع", "المسدد", "الباقي")):
        box.metric("المبلغ الكلي" if c == "المجموع" else c, "{:,.0f}".format(reps[c].sum()))
    cards.caption("الباقي = المبلغ الكلي − المسدد. جدول العمولات جوّه بنفس الصفحة")
    xlsx = None
    with top_box:
        try:
            xlsx = accounts_excel(table, reps, prices)
            excel_button("⬇️ تنزيل الحسابات فقط", xlsx, "reps_accounts.xlsx", "dl_money", True)
            with com_down:
                excel_button("⬇️ تنزيل العمولات فقط", commissions_excel({k: res[k] for k in ("out", "det", "rates", "account")}),
                             "reps_commissions.xlsx", "dl_money_com", True)
        except Exception:
            st.error("ما كدرت أسوي ملف الإكسل، صور هذا الخطأ")
            st.code(traceback.format_exc())
    with info:
        if left:
            st.caption("سطور الشوب ما محسوبة: " + str(left))
        if reps[BUY].sum():
            st.caption("من ضمن المبلغ الكلي، تبب شراء: " + "{:,.0f}".format(reps[BUY].sum()))
        if buy_n:
            st.info("شراء من ملف المستلم من الشركة انضاف على حساب المكاتب: " + str(buy_n) + " سطر، مبلغها "
                    + "{:,.0f}".format(buy_sum))
        if buy_diff:
            st.warning("شراء مكتوب بالملفين ومبلغه مختلف، انحسب مبلغ ملف الشركة: " + " ، ".join(buy_diff[:15]))
        if buy_new:
            st.warning("شراء لمكاتب ما لقيتها بملف المكاتب ولا الوكلاء، انضافت بالاسم المكتوب: " + " ، ".join(buy_new[:15]))
        if len(check):
            st.warning("سطور لازم تراجعها (" + str(len(check)) + "). الخط اللي ما عرفت سعره محسوب صفر")
            st.dataframe(check.astype(str), hide_index=True)
            table_button(check.astype(str), "rows_to_check", "check")
    with reps_box:
        show_table(reps, commas=True, name="reps_total")
    with offices:
        st.subheader("كل المكاتب")
        who = st.selectbox("المندوب", ["كل المندوبين"] + list(reps["المندوب"]), key="money_who")
        shown = table if who == "كل المندوبين" else table[table["المندوب"] == who].reset_index(drop=True)
        st.caption("غير أي سعر من خانة السعر، يتغير لهذا المكتب بس. إذا مسحته يرجع للسعر العام. "
                   + DUE + " = كل مبالغ المكتب − المسدد، ومكتوب مرة وحدة يم أول سطر إله")
        key = "item_edit_" + hashlib.md5("~".join(shown["_id"]).encode("utf-8")).hexdigest()[:10]
        st.session_state["item_shown"] = (key, list(zip(shown["_id"], shown["_g"])))
        view = shown.drop(columns=["_id", "_k", "_g"])
        for c in (COUNT, AMOUNT, "المسدد", DUE):
            view[c] = view[c].map(lambda v: "" if pd.isna(v) else "{:,.0f}".format(v))   # text: English digits with commas
        st.data_editor(view, hide_index=True, key=key, disabled=[c for c in view.columns if c != PRICE],
                       height=min(35 * (len(view) + 1) + 3, 800),
                       column_config={PRICE: st.column_config.NumberColumn(min_value=0, step=250, format="%d")})
    if xlsx is not None:
        excel_button("⬇️ تنزيل الحسابات فقط", xlsx, "reps_accounts.xlsx", "dl_money_end", True)


# ===== tab "حساب المستثمر" =====
# every line (red, use, net) at 2,000 + the whole top-up of the office (column "التبب الكلي") in money.
# "بدون تبب": the lines only. "بدون b": zero for now
INV_LINE = 2000
INV_LINES, INV_TOP, INV_SUM = "مبلغ الخطوط", "التبب الكلي", "الحساب"
try:
    INV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "investor_price.json")
except NameError:
    INV_FILE = "investor_price.json"


def investor_table(acc, line_price, own):
    rows, seen = [], {}
    for r in acc.to_dict("records"):
        n = r["ريد"] + r["يوز"] + r["نت"]
        kinds = {r["_r"], r["_u"], r["_n"]} - {""}
        if r[BUY] or not (n or (r["_all"] and not kinds)):
            continue
        only_b = P_NOB in kinds
        no_b = only_b and "تبب" not in name_key(r["الملاحظة"])
        free = bool(kinds & {P_FREE, P_FREE_NET}) or (only_b and not no_b)
        base = "inv|" + (r[T["office_no"]] or name_key(r[T["office_name"]]))
        seen[base] = seen.get(base, 0) + 1
        key = base + "|" + str(seen[base])
        general = 0.0 if no_b else float(line_price)
        price = float(own.get(key, general))
        top = 0.0 if no_b or free else r["_all"]
        rows.append([key, general, no_b, r["المندوب"], r[T["office_no"]], r[T["office_name"]], r["الملاحظة"], r["ريد"],
                     r["يوز"], r["نت"], n, price, n * price, top, n * price + top])
    return pd.DataFrame(rows, columns=["_id", "_g", "_b", "المندوب", T["office_no"], T["office_name"], "الملاحظة", "ريد",
                                       "يوز", "نت", "عدد الخطوط", PRICE, INV_LINES, INV_TOP, INV_SUM])


@st.cache_data(show_spinner=False, max_entries=8)
def investor_excel(table, line_price, settle=None):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as L
    wb = openpyxl.Workbook()
    ws, wp = wb.active, wb.create_sheet("السعر")
    ws.title = "حساب المستثمر"
    wp.append(["الصنف", "السعر"])
    wp.append(["سعر الخط", line_price])
    heads = list(table.columns[3:])
    col = {h: L(i + 1) for i, h in enumerate(heads)}
    ws.append(heads)
    ready = {}
    for n, row in enumerate(table.to_dict("records"), start=2):
        n_ = str(n)
        ws.append([excel_text(row[h]) for h in heads])
        put = {"عدد الخطوط": "=" + col["ريد"] + n_ + "+" + col["يوز"] + n_ + "+" + col["نت"] + n_,
               INV_LINES: "=" + col["عدد الخطوط"] + n_ + "*" + col[PRICE] + n_,
               INV_SUM: "=" + col[INV_LINES] + n_ + "+" + col[INV_TOP] + n_}
        if not row["_b"] and row[PRICE] == row["_g"]:
            put[PRICE] = "='السعر'!$B$2"
        for h, f in put.items():
            ws[col[h] + n_] = f
            ready[col[h] + n_] = row[h]
    end = len(table) + 2
    ws["A" + str(end)] = "المجموع"
    for h in ("ريد", "يوز", "نت", "عدد الخطوط", INV_LINES, INV_TOP, INV_SUM):
        ws[col[h] + str(end)] = "=SUM(" + col[h] + "2:" + col[h] + str(end - 1) + ")"
        ready[col[h] + str(end)] = table[h].sum()

    def area(h):
        return "'" + ws.title + "'!$" + col[h] + "$2:$" + col[h] + "$" + str(end - 1)

    more = []
    if settle is not None:
        more = settle_sheets(wb, settle, area(T["office_no"]), {settle["account"]: area(INV_SUM)})
    thin = Side(style="thin", color="000000")
    for w in (ws, wp):
        w.sheet_view.rightToLeft = True
        for line in w.iter_rows(min_row=1, max_row=w.max_row, max_col=w.max_column):
            for c in line:
                top = c.row == 1
                c.font = Font(size=FONT_SIZE, bold=top or (w is ws and c.row == end))
                c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
                change = not top and ((w is wp and c.column == 2) or (w is ws and c.row < end and c.column_letter == col[PRICE]))
                color = YELLOW if c.column == 1 or change else GRAY_HEADER if top else GRAY_BODY
                c.fill = PatternFill("solid", start_color=color, end_color=color)
                if not top:
                    c.number_format = "#,##0"
        for i in range(1, w.max_column + 1):
            w.column_dimensions[L(i)].width = 20
        w.freeze_panes = "B2"
    ws.auto_filter.ref = "A1:" + L(len(heads)) + str(end - 1)
    wb.calculation.fullCalcOnLoad = True
    return save_with_results(wb, [ready, {}] + more)


# ----- settlement: account of the office - commissions of its bundles -----
K_FREE, K_NOB, K_NONE = "بدون تبب", "بدون b", "غير معروف"
CAT_NET = "بلا حدود نت"   # the unlimited bundle on a net line
CATS = ["15", "25", "30", "بلا حدود", CAT_NET, "40"]
NO_CAT = "ما تنحسب"


def k_top(m):
    return "مع تبب " + str(m)


KIND_COLS = [k_top(15), K_FREE, K_NOB, k_top(10), k_top(30)]
# commission of one bundle: {kind of the line: {bundle: dinar}}. what is not here has no price yet
DEFAULT_RATES = {
    k_top(15): {"15": 0, "25": 3000, "30": 7000, "بلا حدود": 1000, "40": 4000},
    K_FREE: {"15": 9500, "25": 12000, "30": 16000},
    K_NOB: {"15": 7500, "25": 10000, "30": 12000},
}
for _m in (10, 30):   # with top-up is the same commission, whatever the top-up is
    DEFAULT_RATES[k_top(_m)] = dict(DEFAULT_RATES[k_top(15)])
for _k in KIND_COLS + [K_NONE]:   # these are the same for every kind of line
    DEFAULT_RATES.setdefault(_k, {}).update({"بلا حدود": 1000, CAT_NET: 3000, "40": 4000})
CAT_FREE = "بلا حدود"   # its commission goes only to the offices chosen on the page
FINE, FINE_WHY, FINE_N = "الغرامة", "سبب الغرامة", "عدد الغرامات"
FINE_KINDS = (k_top(15), k_top(10))   # bundles 5 and 10 are a fine only on these lines


def fine_reasons(rows):
    # {reason: True / False per bundle}
    small = rows["label"].map(lambda x: (re.search(r"^(?:باقه )?(?:ريد|يوز)(?: ام)? (5|10)$", name_key(x)) or [None, ""])[1])
    given = rows["kind"].isin(FINE_KINDS)
    red, use = rows["lfam"] == "red", rows["lfam"] == "use"
    to_red, to_use = rows["bfam"] == "red", rows["bfam"] == "use"
    return {"باقة 5": given & (small == "5"), "باقة 10": given & (small == "10"),
            "ريد مسوي يوز": red & to_use, "يوز مسوي ريد": use & to_red,
            "ريد مسوي نت": red & ~to_red & ~to_use, "يوز مسوي نت": use & ~to_red & ~to_use}
try:
    RATES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "commission_rates.json")
except NameError:
    RATES_FILE = "commission_rates.json"


def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def bundle_cat(label):
    # which commission a bundle takes, from its name on the page
    n = name_key(label)
    if "بتعبئه" in n or "راوتر" in n or "بريميوم" in n:
        return NO_CAT
    if "بلا حدود" in n or "12000" in n:
        return "بلا حدود"   # 12000 = the unlimited weekly bundle
    if "اربعين" in n or re.search(r"\b40\b", n):
        return "40"
    if re.search(r"\b(?:ريد|يوز)\b", n):
        m = re.search(r"\b(15|25|30)(?:000)?\b", n)
        if m:
            return m.group(1)
    return NO_CAT


def office_lines(acc):
    # how many lines of every kind an office took, as written in the notes: {key: {red / use / net: {kind: lines}}}
    names = {P_FREE: K_FREE, P_FREE_NET: K_FREE, P_NOB: K_NOB}
    for m in MULTS:
        names[p_line(m)] = names[p_net(m)] = k_top(m)
    out = {}
    for r in acc.to_dict("records"):
        box = out.setdefault(r[T["office_no"]] or name_key(r[T["office_name"]]), {})
        for fam, n, k in (("red", r["ريد"], r["_r"]), ("use", r["يوز"], r["_u"]), ("net", r["نت"], r["_n"])):
            if n > 0:
                pool = box.setdefault(fam, {})
                kind = names.get(k, K_NONE)
                pool[kind] = pool.get(kind, 0) + n
    return out


def bundle_kinds(rows, lines):
    # the kind (with / without top-up) of every bundle, from the lines of the same office and the same type.
    # red all written "مع" and use all written "بدون" -> exact. both kinds in one type: the report does not say
    # which line made the bundle, so they are shared by the number of lines of each kind.
    # returns (list of kinds, offices that were shared)
    kinds, shared = {}, set()
    todo = {}
    for idx, key, label, fam in zip(rows.index, rows["key"], rows["label"], rows["lfam"]):
        box = lines.get(key, {})
        fam = fam if fam in ("red", "use") else "net"
        if fam not in box:
            fam = "all"
        todo.setdefault((key, fam), []).append((label, idx))
    for (key, fam), items in todo.items():
        box = lines.get(key, {})
        pool = dict(box.get(fam, {}))
        if fam == "all":
            for f in ([box[x] for x in ("red", "use") if x in box] or list(box.values())):
                for k, n in f.items():
                    pool[k] = pool.get(k, 0) + n
        if len(pool) < 2:
            kind = next(iter(pool), K_NONE)
            kinds.update({idx: kind for _, idx in items})
            continue
        shared.add(key)
        total, given = sum(pool.values()), dict.fromkeys(pool, 0)
        for n, (_, idx) in enumerate(sorted(items, key=lambda x: (x[0], x[1])), start=1):
            kind = max(pool, key=lambda k: pool[k] / total * n - given[k])   # the kind that is most behind its share
            given[kind] += 1
            kinds[idx] = kind
    return [kinds[i] for i in rows.index], shared


K_ALL = "كل الخطوط"
TOP_LEFT = "التبب الباقي بذمتي"   # "التبب الكلي" of the office - what it received of it
MINUS = ("المسدد", TOP_LEFT)
# the investor carries every cost, so his commissions are the same for every line
INV_RATES = {"15": 9500, "25": 12000, "30": 14000, "بلا حدود": 1000, CAT_NET: 3000, "40": 4000}
NO_BUNDLES = pd.DataFrame({"key": [], "label": [], "lfam": [], "bfam": [], "kind": []}, dtype=object)


def save_commission(part, value):
    # keeps one part of the commission settings in the file
    saved = load_json(RATES_FILE)
    if saved.get(part) != value:
        saved[part] = value
        try:
            with open(RATES_FILE, "w", encoding="utf-8") as f:
                json.dump(saved, f, ensure_ascii=False)
        except OSError:
            pass


def rates_editor(kinds, default, part, key):
    # the table of the commissions. kinds = its columns. returns {kind: {bundle: dinar}}
    key += "_" + hashlib.md5("~".join(list(kinds) + CATS).encode("utf-8")).hexdigest()[:8]   # other columns = another table
    if key + "_start" not in st.session_state:
        old = load_json(RATES_FILE).get(part) or {}
        # bundle 30 was changed in the code: a price saved before is moved once, one typed by hand stays
        moves = (("free30_16000", (K_FREE,), 14000, 16000), ("top30_7000", (k_top(15), k_top(10), k_top(30)), 5000, 7000))
        for mark, where_, before, after in moves if part == "rates" else ():
            if not load_json(RATES_FILE).get(mark):
                for k in where_:
                    if (old.get(k) or {}).get("30") == before:
                        old[k]["30"] = float(after)
                save_commission(mark, True)
        st.session_state[key + "_start"] = pd.DataFrame(
            {k: [(old.get(k) or {}).get(c, default.get(k, {}).get(c)) for c in CATS] for k in kinds},
            dtype="float64").assign(**{"الباقة": CATS})[["الباقة"] + list(kinds)]
    grid = st.data_editor(st.session_state[key + "_start"], hide_index=True, disabled=["الباقة"], key=key,
                          column_config={k: st.column_config.NumberColumn(min_value=0, step=250, format="%d") for k in kinds})
    rates = {k: {c: float(v) for c, v in zip(grid["الباقة"], grid[k]) if pd.notna(v)} for k in kinds}
    save_commission(part, rates)
    return rates


def commission_setup(rows, title):
    # which commission every bundle takes, and the offices of "بلا حدود". title = {office: name}. returns (cats, offices)
    saved = load_json(RATES_FILE)
    labels = sorted(rows["label"].unique())
    if "cats_start" not in st.session_state:
        st.session_state["cats_start"] = dict(saved.get("cats", {}))
        st.session_state["free_start"] = list(saved.get("free_offices", []))
    known, n_of = st.session_state["cats_start"], rows["label"].value_counts()
    cats = {}
    if labels:
        with st.expander("كل باقة ويا عمولة تنحسب (غيرها إذا غلط)"):
            pick = st.data_editor(
                pd.DataFrame({"الباقة": labels, "العدد": [str(int(n_of[x])) for x in labels],
                              "تنحسب": [known.get(x, bundle_cat(x)) for x in labels]}),
                hide_index=True, disabled=["الباقة", "العدد"],
                key="cats_" + hashlib.md5("~".join(labels).encode("utf-8")).hexdigest()[:10],
                column_config={"تنحسب": st.column_config.SelectboxColumn(options=[c for c in CATS if c != CAT_NET] + [NO_CAT], required=True)})
        cats = dict(zip(pick["الباقة"], pick["تنحسب"]))
        own = dict(known)
        own.update({k: v for k, v in cats.items() if v != bundle_cat(k) or k in known})
        save_commission("cats", own)
    free_n = rows[rows["label"].map(cats) == CAT_FREE]["key"].value_counts()
    options = sorted(title, key=lambda k: -int(free_n.get(k, 0)))   # the ones that made it come first
    chosen = st.multiselect(
        "المكاتب اللي راجع عقدها (تاخذ عمولة البلا حدود: 1,000 ريد ويوز، 3,000 نت)", options, default=[k for k in st.session_state["free_start"] if k in title],
        key="free_offices", format_func=lambda k: str(title[k]) + " (" + str(int(free_n.get(k, 0))) + " باقة)")
    if labels:
        save_commission("free_offices", chosen)
        if not chosen and free_n.reindex(options).fillna(0).sum():
            st.info("ما محدد ولا مكتب راجع عقده، فعمولة البلا حدود صفر للكل")
    return cats, set(chosen)


def settlement(base, rows, rates, cats, free_offices, lines, account, fines=True):
    # base = one row per office (index = office key) with the account in the column `account`, and "المسدد" if it is paid here.
    # rows = the bundles with the kind of their line. returns {"out": per office, "det": per office and bundle, ...}
    one_rate = list(rates) == [K_ALL]
    out = base.copy()
    all_rows = rows
    if len(rows):
        # unlimited on a net line has its own commission
        on_net = (rows["label"].map(cats) == CAT_FREE) & ~rows["lfam"].isin(["red", "use"])
        rows = rows.assign(label=rows["label"].where(~on_net, rows["label"] + " (خط نت)"))
        cats = dict(cats, **{x: CAT_NET for x in rows.loc[on_net, "label"].unique()})
    cnt = rows.groupby(["key", "label", "kind"]).size().reset_index(name="n") if len(rows) else rows.assign(n=0)
    if one_rate and len(cnt):
        cnt = cnt.assign(kind=K_ALL).groupby(["key", "label", "kind"])["n"].sum().reset_index()
    away = cnt[~cnt["key"].isin(out.index)]
    det = []
    for r in cnt[cnt["key"].isin(out.index)].to_dict("records"):
        cat = cats.get(r["label"], NO_CAT)
        rate = rates.get(r["kind"], {}).get(cat)
        if cat in (CAT_FREE, CAT_NET) and r["key"] not in free_offices:
            rate = 0.0   # not one of the chosen offices
        det.append([r["key"], out.at[r["key"], T["office_name"]], r["kind"], r["label"], cat, int(r["n"]),
                    float(rate or 0), r["n"] * float(rate or 0), cat != NO_CAT and rate is None])
    det = pd.DataFrame(det, columns=["رقم المكتب", T["office_name"], "نوع الخط", "الباقة", "الصنف", "العدد",
                                     COMM_ONE, COM, "_no"])
    d = det.groupby("رقم المكتب")
    out.insert(2, "نوع الخط", [" + ".join(sorted({x for f in lines.get(k, {}).values() for x in f})) or K_NONE for k in out.index])
    place = list(out.columns).index(account) + 1
    out.insert(place, "عدد الباقات", d["العدد"].sum().reindex(out.index).fillna(0).astype(int))
    out.insert(place + 1, COM, d[COM].sum().reindex(out.index).fillna(0).astype(float))
    out["الصافي"] = out[account] - out[COM] - sum(out[c] for c in MINUS if c in out.columns)
    per = {}
    if fines and len(rows):
        why = fine_reasons(all_rows)
        any_fine = pd.concat(why, axis=1).any(axis=1)   # one bundle is one fine, even with two reasons
        per = {w: v.groupby(rows["key"]).sum() for w, v in why.items()}
        out[FINE_N] = any_fine.groupby(rows["key"]).sum().reindex(out.index).fillna(0).astype(int)
    elif fines:
        out[FINE_N] = 0
    if fines:
        out.insert(1, FINE, ["عنده غرامة" if n else "" for n in out[FINE_N]])
        out.insert(2, FINE_WHY, [" ، ".join(w + ": " + str(int(c[k])) for w, c in per.items() if c.get(k, 0)) for k in out.index])
    out.insert(0, "رقم المكتب", list(out.index))
    return {"out": out.reset_index(drop=True), "det": det.drop(columns="_no"), "no": det[det["_no"]], "rates": rates,
            "away": (int(away["n"].sum()) if len(away) else 0, away["key"].nunique()), "account": account}


def settle_view(res, key, name):
    # the office box, its numbers and the table
    out, det, account = res["out"], res["det"], res["account"]
    names = {k: (n + " - " + k if n != k else n) for k, n in zip(out["رقم المكتب"], out[T["office_name"]])}
    who = st.selectbox("اكتب اسم المكتب أو رقمه", ["كل المكاتب"] + list(names), key=key, format_func=lambda k: names.get(k, k))
    one = out if who == "كل المكاتب" else out[out["رقم المكتب"] == who]
    shown = [c for c in ("عدد الخطوط", INV_TOP, "عدد الباقات", account, COM) + MINUS + ("الصافي",) if c in out.columns]
    for at in range(0, len(shown), 4 if len(shown) > 6 else 6):   # up to 6 numbers in one line
        part = shown[at:at + (4 if len(shown) > 6 else 6)]
        for box, c in zip(st.columns(4 if len(shown) > 6 else len(shown)), part):
            box.metric(c, "{:,.0f}".format(one[c].sum()))
    st.caption("الصافي = " + account + " − العمولات" + "".join(" − " + c for c in MINUS if c in out.columns))
    if who != "كل المكاتب":
        st.caption("نوع الخط: " + one["نوع الخط"].iloc[0])
        if FINE in one.columns and one[FINE].iloc[0]:
            st.error("⚠️ عنده غرامة (" + str(one[FINE_N].iloc[0]) + ") | " + one[FINE_WHY].iloc[0])
        mine = det[det["رقم المكتب"] == who][["الباقة", "نوع الخط", "الصنف", "العدد", COMM_ONE, COM]]
        if len(mine):
            show_table(mine.reset_index(drop=True), commas=True, name=name + "_office")
        else:
            st.info("هذا المكتب ما مسوي ولا باقة بالتقرير")
    else:
        show_table(out, commas=True, name=name)
    if len(res["no"]):
        g = res["no"].groupby(["نوع الخط", "الصنف"])["العدد"].sum()
        st.warning("باقات ماكو إلها سعر عمولة وانحسبت صفر: " + " ، ".join(
            "باقة " + c + " على خط " + k + " (" + str(int(n)) + ")" for (k, c), n in g.items()))
    if res["away"][0]:
        st.caption("باقات لمكاتب مو موجودة بهذا الحساب وما انحسبت: " + str(res["away"][0]) + " باقة لـ " + str(res["away"][1]) + " مكتب")


def settle_sheets(wb, res, num_area, sums):
    # adds "المقاصة", "تفصيل الباقات" and "أسعار العمولات" with formulas. num_area = the office numbers in the accounts sheet,
    # sums = {column of the settlement: its amounts there}. returns the results of the formulas
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as L
    out, det, rates = res["out"], res["det"], res["rates"]
    wo, wd, wr = wb.create_sheet("المقاصة"), wb.create_sheet("تفصيل الباقات"), wb.create_sheet("أسعار العمولات")
    wr.append(["الباقة"] + list(rates))
    where = {}
    for i, c in enumerate(CATS, start=2):
        wr.append([c] + [rates[k].get(c) for k in rates])
        where.update({(k, c): "'أسعار العمولات'!$" + L(j) + "$" + str(i) for j, k in enumerate(rates, start=2)})
    d_heads, d_ready = list(det.columns), {}
    wd.append(d_heads)
    for n, row in enumerate(det.to_dict("records"), start=2):
        wd.append([excel_text(row[h]) for h in d_heads])
        ref = where.get((row["نوع الخط"], row["الصنف"]))
        if ref and row[COMM_ONE] == (rates[row["نوع الخط"]].get(row["الصنف"]) or 0):
            wd["G" + str(n)] = "=" + ref
            d_ready["G" + str(n)] = row[COMM_ONE]
        wd["H" + str(n)] = "=F" + str(n) + "*G" + str(n)
        d_ready["H" + str(n)] = row[COM]
    d_last = str(max(2, len(det) + 1))
    heads, ready = list(out.columns), {}
    oc = {h: L(i + 1) for i, h in enumerate(heads)}
    wo.append(heads)
    end = len(out) + 2
    for n, row in enumerate(out.to_dict("records"), start=2):
        n_ = str(n)
        wo.append([excel_text(row[h]) for h in heads])
        me = "$" + oc["رقم المكتب"] + n_
        put = {COM: "=SUMIFS('تفصيل الباقات'!$H$2:$H$" + d_last + ",'تفصيل الباقات'!$A$2:$A$" + d_last + "," + me + ")",
               "الصافي": "=" + oc[res["account"]] + n_ + "-" + oc[COM] + n_ + "".join("-" + oc[c] + n_ for c in MINUS if c in oc)}
        if str(row["رقم المكتب"]).isdigit():
            put.update({h: "=SUMIFS(" + a + "," + num_area + "," + me + ")" for h, a in sums.items()})
        for h, f in put.items():
            wo[oc[h] + n_] = f
            ready[oc[h] + n_] = row[h]
    wo["A" + str(end)] = "المجموع"
    for h in heads:
        if pd.api.types.is_numeric_dtype(out[h]):
            wo[oc[h] + str(end)] = "=SUM(" + oc[h] + "2:" + oc[h] + str(end - 1) + ")"
            ready[oc[h] + str(end)] = out[h].sum()
    wo.auto_filter.ref = "A1:" + L(len(heads)) + str(end - 1)
    thin = Side(style="thin", color="000000")
    for w in (wo, wd, wr):
        w.sheet_view.rightToLeft = True
        for line in w.iter_rows(min_row=1, max_row=w.max_row, max_col=w.max_column):
            for c in line:
                top = c.row == 1
                c.font = Font(size=FONT_SIZE, bold=top or (w is wo and c.row == end))
                c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
                color = YELLOW if c.column == 1 or (w is wr and not top) else GRAY_HEADER if top else GRAY_BODY
                c.fill = PatternFill("solid", start_color=color, end_color=color)
                if not top:
                    c.number_format = "#,##0"
        for i in range(1, w.max_column + 1):
            w.column_dimensions[L(i)].width = 38 if w.cell(1, i).value == FINE_WHY else 20
        w.freeze_panes = "B2"
    return [ready, d_ready, {}]


@st.cache_data(show_spinner=False, max_entries=8)
def commissions_excel(settle):
    # the commissions alone, in a file of their own
    import openpyxl
    wb = openpyxl.Workbook()
    first = wb.active
    results = settle_sheets(wb, settle, "", {})
    wb.remove(first)
    wb.calculation.fullCalcOnLoad = True
    return save_with_results(wb, results)


def by_bundle_table(res):
    # the third table: one row per office (two if it has lines with and without top-up), and side by side for every
    # bundle: how many, multiplied by what, and the amount. then the whole commission of the office
    det = res["det"][res["det"]["الصنف"].isin(CATS)]
    reps = dict(zip(res["out"]["رقم المكتب"], res["out"]["المندوب"]))
    rows = []
    for (key, name, kind), g in det.groupby(["رقم المكتب", T["office_name"], "نوع الخط"], sort=False):
        row = {"رقم المكتب": key, T["office_name"]: name, "المندوب": reps.get(key, ""), "نوع الخط": kind}
        for c in CATS:
            one = g[g["الصنف"] == c]
            row["عدد " + c] = int(one["العدد"].sum())
            row["مضروب " + c] = float(one[COMM_ONE].max()) if len(one) else 0.0
            row["مبلغ " + c] = float(one[COM].sum())
        row["مجموع العمولات"] = float(g[COM].sum())
        rows.append(row)
    cols = ["رقم المكتب", T["office_name"], "المندوب", "نوع الخط"] + [a + c for c in CATS for a in ("عدد ", "مضروب ", "مبلغ ")]
    out = pd.DataFrame(rows, columns=cols + ["مجموع العمولات"])
    if list(res["rates"]) == [K_ALL]:
        out = out.drop(columns="نوع الخط")   # one commission for every line
    return out.sort_values("مجموع العمولات", ascending=False, kind="stable").reset_index(drop=True)


@st.cache_data(show_spinner=False, max_entries=8)
def by_bundle_excel(table):
    # the same table with formulas: count x price, and the sum of the office
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as L
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "حسب العمولات"
    heads, ready = list(table.columns), {}
    col = {h: L(i + 1) for i, h in enumerate(heads)}
    ws.append(heads)
    end = len(table) + 2
    for n, row in enumerate(table.to_dict("records"), start=2):
        n_ = str(n)
        ws.append([excel_text(row[h]) for h in heads])
        put = {"مبلغ " + c: "=" + col["عدد " + c] + n_ + "*" + col["مضروب " + c] + n_ for c in CATS}
        put["مجموع العمولات"] = "=" + "+".join(col["مبلغ " + c] + n_ for c in CATS)
        for h, f in put.items():
            ws[col[h] + n_] = f
            ready[col[h] + n_] = row[h]
    ws["A" + str(end)] = "المجموع"
    for h in heads:
        if h.startswith(("عدد ", "مبلغ ")) or h == "مجموع العمولات":
            ws[col[h] + str(end)] = "=SUM(" + col[h] + "2:" + col[h] + str(end - 1) + ")"
            ready[col[h] + str(end)] = table[h].sum()
    thin = Side(style="thin", color="000000")
    ws.sheet_view.rightToLeft = True
    for line in ws.iter_rows(min_row=1, max_row=end, max_col=len(heads)):
        for c in line:
            top, h = c.row == 1, heads[c.column - 1]
            c.font = Font(size=FONT_SIZE, bold=top or c.row == end)
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
            can_change = not top and c.row < end and h.startswith("مضروب ")
            color = YELLOW if c.column == 1 or can_change else GRAY_HEADER if top else GRAY_BODY
            c.fill = PatternFill("solid", start_color=color, end_color=color)
            if not top:
                c.number_format = "#,##0"
    for i in range(1, len(heads) + 1):
        ws.column_dimensions[L(i)].width = 26 if i == 2 else 18
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = "A1:" + L(len(heads)) + str(end - 1)
    wb.calculation.fullCalcOnLoad = True
    return save_with_results(wb, [ready])


def by_bundle_view(res, name):
    st.divider()
    st.header("3. جدول حسب العمولات")
    table = by_bundle_table(res)
    if len(table) == 0:
        st.info("ماكو باقات إلها عمولة. ارفع تقرير الباقات بالتبويب الأول")
        return
    st.caption("لكل باقة: عددها × المضروب = المبلغ")
    for box, c in zip(st.columns(len(CATS)), CATS):
        box.metric("باقة " + c, "{:,.0f}".format(table["مبلغ " + c].sum()))
        box.caption("{:,}".format(int(table["عدد " + c].sum())) + " باقة")
    st.metric("مجموع العمولات", "{:,.0f}".format(table["مجموع العمولات"].sum()))
    show_table(table, commas=True, name=name + "_table")
    excel_button("⬇️ تنزيل جدول حسب العمولات", by_bundle_excel(table), name + ".xlsx", "dl_" + name, True)


def office_base(df, account, total, extra):
    # one row per office from a table of rows. extra = {new column: column to sum}
    keys = [a or name_key(b) for a, b in zip(df[T["office_no"]], df[T["office_name"]])]
    g = df.assign(_key=keys).groupby("_key", sort=False)
    out = pd.DataFrame({T["office_name"]: g[T["office_name"]].first(), "المندوب": g["المندوب"].first()})
    for new, old in extra.items():
        if new != "المسدد":
            out[new] = g[old].sum()
    out[account] = g[total].sum()
    if "المسدد" in extra:
        out["المسدد"] = g[extra["المسدد"]].sum()
    return out


def add_offices(base, keys, agents_df):
    # offices that made bundles but took no lines in the offices file: rows with zeros, name and rep from the agents file
    names = dict(zip(agents_df["key"], agents_df[T["office_name"]]))
    reps = {k: str(v).strip() for k, v in zip(agents_df["key"], agents_df[T["rep"]]) if not pd.isna(v) and str(v).strip()}
    by_key = {name_key(r): r for r in base["المندوب"]}   # the same rep written a little differently is one rep
    extra = pd.DataFrame({c: [0.0] * len(keys) for c in base.columns if c not in (T["office_name"], "المندوب")}, index=keys)
    extra[T["office_name"]] = ["بدون رقم مكتب" if k == "بدون رقم" else names.get(k, T["unmatched"]) for k in keys]
    extra["المندوب"] = [by_key.get(name_key(reps.get(k, "")), reps.get(k, REP_NONE)) for k in keys]
    return pd.concat([base, extra[list(base.columns)]])


def investor_page(ctx):
    st.title("حساب المستثمر")
    top_box = st.container()
    raw = ctx["off_raw"]
    if raw is None or ctx["agents"] is None:
        st.info("ارفع بالتبويب الأول ملف الوكلاء و" + TBB_OFF + " حتى يطلع الحساب")
        return
    if detect_kind(raw) != "xlsx":
        st.error("احفظ ملف المكاتب بصيغة xlsx")
        return
    rows, heads, where = read_accounts(raw, PICKED.get(TBB_OFF))
    need = {"red": "ريد", "use": "يوز", "net": "نت", "note": "ملاحظات", "all": "التبب الكلي"}
    miss = [v for k, v in need.items() if k not in where]
    if miss:
        st.error("ما لقيت هذي الأعمدة بملف المكاتب: " + " ، ".join(miss))
        return
    if "inv_start" not in st.session_state:
        try:
            with open(INV_FILE, "r", encoding="utf-8") as f:
                st.session_state["inv_start"] = int(json.load(f))
        except Exception:
            st.session_state["inv_start"] = INV_LINE
    line_price = st.number_input("سعر الخط (ريد ويوز ونت)", min_value=0, step=250, value=st.session_state["inv_start"],
                                 key="inv_price")
    if line_price != st.session_state["inv_start"]:
        try:
            with open(INV_FILE, "w", encoding="utf-8") as f:
                json.dump(int(line_price), f)
        except OSError:
            pass
    acc, _, _ = account_rows(rows, heads, where, [], False, ctx["agents"])
    ctx["acc"] = acc
    ctx["shop_out"] = []
    ctx["acc_all"] = account_rows(rows, heads, where, [], False, ctx["agents"], True, ctx["shop_out"])[0]   # for the market
    table = investor_table(acc, line_price, take_item_edits("inv_shown"))
    if len(table) == 0:
        st.info("ماكو خطوط بهذا الشيت")
        return
    m = st.columns(4) + st.columns(4)
    m[0].metric("عدد الخطوط", "{:,.0f}".format(table["عدد الخطوط"].sum()))
    m[1].metric(INV_LINES, "{:,.0f}".format(table[INV_LINES].sum()))
    m[2].metric(INV_TOP, "{:,.0f}".format(table[INV_TOP].sum()))
    m[3].metric("حساب المستثمر", "{:,.0f}".format(table[INV_SUM].sum()))
    odd = table[(table[INV_TOP] == 0) & ~table["_b"] & ~table["الملاحظة"].map(lambda x: "بدون" in name_key(x))]
    blank = table[table["الملاحظة"].map(lambda x: "تبب" not in name_key(x)) & ~table["_b"]]
    if len(odd):
        st.warning("مكتوب مع تبب والتبب الكلي فارغ أو صفر (انحسبت الخطوط بس): " + " ، ".join(odd[T["office_name"]].head(15)))
    if len(blank):
        st.warning("مكاتب بدون ملاحظة واضحة، انحسب تببها عادي: " + " ، ".join(blank[T["office_name"]].head(15)))
    both = table[table["الملاحظة"].map(lambda x: "بدون" in name_key(x) and "مع" in name_key(x).split())]
    if len(both):
        st.warning("ملاحظة بيها مع وبدون بنفس السطر، انحسب السطر كله بدون. افصلهم بسطرين: " + " ، ".join(both[T["office_name"]].head(15)))
    com = ctx["com"] or {"rows": NO_BUNDLES, "cats": {}, "lines": office_lines(acc)}
    rows_b = com["rows"]
    if ctx["bundle_lost"] is not None and len(ctx["bundle_lost"]):
        rows_b = pd.concat([rows_b, ctx["bundle_lost"].assign(kind=K_NONE)], ignore_index=True)
    cats = {x: com["cats"].get(x, bundle_cat(x)) for x in rows_b["label"].unique()}
    # bundles of red and use lines, and from the net lines only the unlimited one
    good = rows_b["lfam"].isin(["red", "use"]) | (rows_b["label"].map(cats) == CAT_FREE)
    net_n = int((~good).sum())
    rows_b = rows_b[good]
    base = office_base(table, "حساب المستثمر", INV_SUM, {"عدد الخطوط": "عدد الخطوط", INV_TOP: INV_TOP})
    # every office of the bundles report is here, also when it took no lines in the offices file
    more = [k for k in rows_b["key"].unique() if k not in base.index]
    if more:
        base = add_offices(base, more, ctx["agents"])
    # what the offices paid (as in the rep accounts) and the credit they did not receive yet
    paid = {}
    if ctx["rep_out"] is not None:
        paid = {k: float(v) for k, v in zip(ctx["rep_out"]["رقم المكتب"], ctx["rep_out"]["المسدد"]) if v}
        only_paid = [k for k in paid if k not in base.index]
        if only_paid:
            base = add_offices(base, only_paid, ctx["agents"])
            who = dict(zip(ctx["rep_out"]["رقم المكتب"], ctx["rep_out"][T["office_name"]]))
            base.loc[only_paid, T["office_name"]] = [who[k] for k in only_paid]
    base["المسدد"] = [paid.get(k, 0.0) for k in base.index]
    got = acc.groupby([a or name_key(b) for a, b in zip(acc[T["office_no"]], acc[T["office_name"]])])["_recv"].sum()
    got = got.reindex(base.index).fillna(0.0).astype(float)
    base[TOP_LEFT] = (base[INV_TOP] - got).clip(lower=0.0) if "recv" in where else 0.0
    over = base[(got > base[INV_TOP]) & (base[INV_TOP] > 0)]
    accounts, commissions = st.container(), st.container()
    with commissions:
        st.divider()
        st.header("2. جدول العمولات")
        st.caption("كل الباقات بعمولة بدون تبب، بشرط الخط ريد أو يوز. ومن خطوط النت بس البلا حدود")
        if ctx["bundle_rows"] is None:
            st.info("ارفع تقرير الباقات بالتبويب الأول حتى تنحسب العمولات")
        view_box = st.container()
        st.markdown("**أسعار العمولات**")
        rates = rates_editor([K_ALL], {K_ALL: INV_RATES}, "inv_rates", "inv_rates_edit")
        res = settlement(base, rows_b, rates, cats, set(base.index), com["lines"], "حساب المستثمر", fines=False)
        ctx["inv_out"] = res["out"]
        m[4].metric(COM, "{:,.0f}".format(res["out"][COM].sum()))
        m[5].metric("المسدد", "{:,.0f}".format(res["out"]["المسدد"].sum()))
        m[6].metric(TOP_LEFT, "{:,.0f}".format(res["out"][TOP_LEFT].sum()))
        m[7].metric("الصافي", "{:,.0f}".format(res["out"]["الصافي"].sum()))
        with view_box:
            settle_view(res, "settle_who", "investor_commissions_table")
            st.caption(TOP_LEFT + " = التبب الكلي (H) − التبب المستلم (I) لكل مكتب")
            if "recv" not in where:
                st.warning("ما لقيت عمود التبب المستلم بملف المكاتب، فالتبب الباقي محسوب صفر")
            if not paid:
                st.warning("المسدد طالع صفر. تأكد من عمود المبلغ المسدد بتبويب حسابات المندوبين")
            if len(over):
                st.warning("مكاتب مستلمة تبب أكثر من التبب الكلي، انحسب الباقي إلها صفر: "
                           + " ، ".join(str(x) for x in over[T["office_name"]].head(15)))
            det = res["det"]
            free = det[det["الصنف"] == NO_CAT].groupby("الباقة")["العدد"].sum().sort_values(ascending=False)
            st.caption("باقات انحسبت عمولتها: " + "{:,}".format(int(det["العدد"].sum() - free.sum()))
                       + " | باقات ريد ويوز ما إلها سعر عمولة: " + "{:,}".format(int(free.sum()))
                       + " | باقات ثانية على خطوط مو ريد ولا يوز: " + "{:,}".format(net_n))
            excel_button("⬇️ تنزيل عمولات المستثمر فقط",
                         commissions_excel({k: res[k] for k in ("out", "det", "rates", "account")}),
                         "investor_commissions.xlsx", "dl_inv_com", True)
            if more:
                st.caption("منها مكاتب مو موجودة بملف المكاتب، حسابها صفر وعمولاتها محسوبة: " + str(len(more)))
            if len(free):
                with st.expander("الباقات اللي ما إلها سعر عمولة"):
                    free_df = pd.DataFrame({"الباقة": list(free.index), "العدد": [int(v) for v in free]})
                    st.dataframe(free_df.astype(str), hide_index=True)
                    table_button(free_df, "bundles_without_commission", "free_bundles")
        by_bundle_view(res, "investor_by_bundle")
    xlsx = None
    with top_box:
        try:
            xlsx = investor_excel(table, line_price, {k: res[k] for k in ("out", "det", "rates", "account")})
            excel_button("⬇️ تنزيل حساب المستثمر كامل (الحساب والعمولات)", xlsx, "investor_account.xlsx", "dl_inv", True)
        except Exception:
            st.error("ما كدرت أسوي ملف الإكسل، صور هذا الخطأ")
            st.code(traceback.format_exc())
    with accounts:
        st.header("1. جدول الحساب")
        st.caption("غير السعر لأي مكتب من خانة السعر. إذا مسحته يرجع للسعر العام")
        key = "inv_edit_" + hashlib.md5("~".join(table["_id"]).encode("utf-8")).hexdigest()[:10]
        st.session_state["inv_shown"] = (key, list(zip(table["_id"], table["_g"])))
        view = table.drop(columns=["_id", "_g", "_b"])
        for c in ("ريد", "يوز", "نت", "عدد الخطوط", INV_LINES, INV_TOP, INV_SUM):
            view[c] = view[c].map(lambda v: "{:,.0f}".format(v))
        st.data_editor(view, hide_index=True, key=key, disabled=[c for c in view.columns if c != PRICE],
                       height=min(35 * (len(view) + 1) + 3, 800),
                       column_config={PRICE: st.column_config.NumberColumn(min_value=0, step=250, format="%d")})
        excel_button("⬇️ تنزيل جدول حساب المستثمر فقط", investor_excel(table, line_price), "investor_only.xlsx", "dl_inv_end", True)


# ===== tab "حسابات المندوبين": top-up =====
REP_NONE = "بدون مندوب"


def rep_accounts(rec, off, agents_df):
    # returns (one row per rep, one row per office). rec can be None
    has_rec = rec is not None
    t, _ = topup_compare(rec if has_rec else off.iloc[0:0], off, agents_df)
    rows = pd.DataFrame({
        T["rep"]: t[T["rep"]], T["office_no"]: t[T["office_no"]], T["office_name"]: t[T["office_name"]],
        "التبب بملف المكاتب": t["بملف المكاتب"],
    })
    if has_rec:
        rows["من الشركة"], rows["الفرق"], rows["الحالة"] = t["من الشركة"], t["الفرق"], t["الحالة"]
    # the same rep written a little differently is one rep
    first = {}
    for r in rows[T["rep"]]:
        first.setdefault(name_key(r), str(r).strip())
    rows[T["rep"]] = [first[name_key(r)] if name_key(r) else REP_NONE for r in rows[T["rep"]]]
    g = rows.groupby(T["rep"])
    out = pd.DataFrame({"عدد المكاتب": g.size()})
    for c in ("التبب بملف المكاتب", "من الشركة", "الفرق"):
        if c in rows.columns:
            out[c] = g[c].sum()
    if has_rec:
        out["مكاتب بيها اختلاف"] = g["الحالة"].apply(lambda x: int((~x.isin([ST_OK, ""])).sum()))
    out = out.sort_values("التبب بملف المكاتب", ascending=False).reset_index()
    return out, rows.sort_values("التبب بملف المكاتب", ascending=False, kind="stable").reset_index(drop=True)


def rep_page(ctx):
    st.title("حسابات المندوبين")
    tab_money, tab_top = st.tabs(["الحسابات والعمولات", "التبب"])
    with tab_money:
        accounts = st.container()
        commissions = st.container()   # the second table, under the accounts on the same page
        with accounts:
            st.header("1. جدول الحسابات")
            money_page(ctx, commissions)
    with tab_top:
        rep_topup(ctx)


def rep_topup(ctx):
    if ctx.get("off_all") is None or ctx.get("agents") is None:
        st.info("ارفع بالتبويب الأول ملف الوكلاء و" + TBB_OFF + " حتى تطلع حسابات المندوبين")
        return
    table, rows = rep_accounts(ctx["rec_all"], ctx["off_all"], ctx["agents"])
    if len(table) == 0:
        st.info("ماكو مكاتب بالملف")
        return
    st.caption("بدون الشراء والشوب. التبب للملف كله")
    m = st.columns(3)
    m[0].metric("عدد المندوبين", int((table[T["rep"]] != REP_NONE).sum()))
    m[1].metric("عدد المكاتب", int(table["عدد المكاتب"].sum()))
    m[2].metric("مجموع التبب", "{:,.0f}".format(table["التبب بملف المكاتب"].sum()))
    show_table(table, commas=True, name="reps_topup")
    st.subheader("حساب مندوب")
    who = st.selectbox("المندوب", list(table[T["rep"]]), key="rep_who")
    show_table(rows[rows[T["rep"]] == who].reset_index(drop=True), commas=True, name="rep_topup_offices")
    sheets, used = [], {"المندوبين"}
    for r in table[T["rep"]]:
        nm = base = re.sub(r"[\\/*?:\[\]]", " ", r).strip()[:26] or "مندوب"
        n = 2
        while nm in used:
            nm = base + " " + str(n)
            n += 1
        used.add(nm)
        sheets.append((nm, rows[rows[T["rep"]] == r].reset_index(drop=True)))
    excel_button("تحميل تبب المندوبين (إكسل)", format_excel(table, sheets, first_name="المندوبين", commas=True), "تبب المندوبين.xlsx", "dl_reps")


# ===== tab "صافي للشركة": the two accounts of every office side by side =====
C_ACC, C_COM, C_PAID, C_LEFT = "حساب المكتب", "عمولات المكتب", "المسدد", "الباقي على المكتب"
C_INV, C_ICOM, C_INET = "المبلغ الكلي للمستثمر", "عمولات المستثمر", "صافي المستثمر"
C_MORE, C_NET = "شهري وأجهزة وتبب شراء", "الصافي للشركة"


def company_table(money, rep_out, inv_out):
    # one row per office: what the office pays, what goes to the investor, and what is left for the company.
    # monthly / devices / purchased credit are not in the investor account, so they stay out of the net
    a = rep_out.set_index("رقم المكتب")
    b = inv_out.set_index("رقم المكتب")
    more = money[~money[ITEM].isin([LINE, NET])]
    more_of = more.groupby([x or name_key(y) for x, y in zip(more[T["office_no"]], more[T["office_name"]])])[AMOUNT].sum()
    t = a[["المندوب", T["office_name"], "حساب المكتب", COM, "المسدد"]].copy()
    t.columns = ["المندوب", T["office_name"], C_ACC, C_COM, C_PAID]
    t.insert(1, T["office_no"], [k if str(k).isdigit() else "" for k in t.index])
    t[C_LEFT] = t[C_ACC] - t[C_COM] - t[C_PAID]
    t[C_INV] = b["حساب المستثمر"].reindex(t.index).fillna(0.0)
    t[C_ICOM] = b[COM].reindex(t.index).fillna(0.0)
    t[C_INET] = t[C_INV] - t[C_ICOM]
    t[C_MORE] = more_of.reindex(t.index).fillna(0.0)
    t[C_NET] = (t[C_ACC] - t[C_MORE] - t[C_COM]) - t[C_INET]
    return t.sort_values(C_ACC, ascending=False, kind="stable").reset_index(drop=True)


def company_page(ctx):
    st.title("صافي للشركة")
    top_box = st.container()
    if ctx["rep_out"] is None or ctx["inv_out"] is None:
        st.info("ارفع بالتبويب الأول ملف الوكلاء و" + TBB_OFF + " وتقرير الباقات حتى يطلع الصافي")
        return
    if ctx["bundle_rows"] is None:
        st.warning("تقرير الباقات ما مرفوع، فالعمولات محسوبة صفر والصافي مو صحيح")
    table = company_table(ctx["money"], ctx["rep_out"], ctx["inv_out"])
    out_of = ctx["inv_out"][COM].sum() - table[C_ICOM].sum()
    if out_of:
        st.caption("عمولات مستثمر لمكاتب مو موجودة بملف المكاتب، وما داخلة بهذا التبويب: " + "{:,.0f}".format(out_of))
    company_view(table, top_box)


def company_view(table, top_box):
    sums = [C_ACC, C_COM, C_PAID, C_LEFT, C_INV, C_ICOM, C_INET, C_MORE, C_NET]
    by_rep = table.groupby("المندوب")[sums].sum()
    by_rep.insert(0, "عدد المكاتب", table.groupby("المندوب").size())
    by_rep = by_rep.sort_values(C_ACC, ascending=False).reset_index()
    names = {n: (a + " - " + b if b else a) for n, (a, b) in enumerate(zip(table[T["office_name"]], table[T["office_no"]]))}
    c1, c2 = st.columns(2)
    who = c1.selectbox("المندوب", ["كل المندوبين"] + list(by_rep["المندوب"]), key="comp_rep")
    rows = table if who == "كل المندوبين" else table[table["المندوب"] == who]
    pick = c2.selectbox("اكتب اسم المكتب أو رقمه", ["كل المكاتب"] + list(rows.index), key="comp_office",
                        format_func=lambda n: names.get(n, n))
    if pick != "كل المكاتب":
        rows = rows.loc[[pick]]

    def cards(title, cols, note):
        st.markdown("**" + title + "**")
        for box, c in zip(st.columns(4), cols):
            box.metric(c, "{:,.0f}".format(rows[c].sum()))
        st.caption(note)

    cards("اللي يدفعه المكتب", (C_ACC, C_COM, C_PAID, C_LEFT), "الباقي على المكتب = الحساب − العمولات − المسدد")
    cards("اللي يروح للمستثمر", (C_INV, C_ICOM, C_INET), "صافي المستثمر = المبلغ الكلي − العمولات")
    cards("اللي يبقى للشركة", (C_NET, C_MORE),
          "الصافي للشركة = (حساب الخطوط − عمولات المكتب) − صافي المستثمر. الشهري والأجهزة وتبب الشراء ما داخلين بيه")
    show_table(rows.reset_index(drop=True), commas=True, name="company_net_table")
    if pick == "كل المكاتب" and who == "كل المندوبين":
        st.subheader("المجموع لكل مندوب")
        show_table(by_rep, commas=True, name="company_net_reps")

    def with_total(df):
        last = {x: df[x].sum() if x in sums or x == "عدد المكاتب" else "" for x in df.columns}
        last[df.columns[0]] = "المجموع"
        return pd.concat([df, pd.DataFrame([last])], ignore_index=True)

    with top_box:
        excel_button("⬇️ تنزيل صافي الشركة",
                     format_excel(with_total(table), [("المندوبين", with_total(by_rep))], first_name="صافي للشركة", commas=True),
                     "company_net.xlsx", "dl_comp", True)


# ===== tab "السوك": account by activation =====
# the credit belongs to the activated lines only: red / use x 15 and net x 10, against the credit the office received.
# the lines that are still in the market are counted at 2,000
QUALITY_TYPE = {"2": "net", "93": "red", "4": "red", "32": "use"}   # quality report: B = type, C = office number
M_GOT, M_ACT, M_LEFT, M_OVER = "الخطوط المستلمة", "المفعّل", "الخطوط الباقية", "تفعيل أكثر من المستلم"
M_RU, M_NT, M_DUE, M_TOP, M_TOPLEFT = "مفعّل ريد ويوز", "مفعّل نت", "تبب المفعّل", "التبب المستلم مني", "باقي التبب إلي"
M_MONEY, M_SUM, M_NET = "مبلغ الخطوط الباقية", "المجموع إلي", "الصافي إلي"


def quality_counts(q):
    # activated lines per office and type from the quality report: {office: {red / use / net: lines}} or None
    if q.shape[1] < 3:
        return None
    kind = q.iloc[:, 1].map(lambda x: QUALITY_TYPE.get(re.sub(r"\.0+$", "", str(x).strip())))
    if kind.notna().mean() < 0.3:
        return None
    d = pd.DataFrame({"key": q.iloc[:, 2].apply(office_key), "fam": kind}).dropna()
    out = {}
    for (k, f), n in d.groupby(["key", "fam"]).size().items():
        out.setdefault(k, {})[f] = int(n)
    return out


def bundle_counts(rows):
    # the same from the bundles report: a line that made more than one bundle counts once
    d = pd.DataFrame({"key": rows["key"], "fam": rows["lfam"].where(rows["lfam"].isin(["red", "use"]), "net"),
                      "line": rows["line"]})
    d = d[d["line"].isna() | ~d.duplicated(subset=["key", "line"])]
    out = {}
    for (k, f), n in d.groupby(["key", "fam"]).size().items():
        out.setdefault(k, {})[f] = int(n)
    return out


def market_table(acc, active, com, price, x_line, x_net):
    # com = {office: commissions}. lines written "بدون" took no credit, so none is counted on them
    lines = office_lines(acc)
    own = acc[acc[BUY] == 0]
    keys = [a or name_key(b) for a, b in zip(own[T["office_no"]], own[T["office_name"]])]
    got_top = own.groupby(keys)["_recv"].sum()
    names, reps = {}, {}
    for k, nm, who in zip(keys, own[T["office_name"]], own["المندوب"]):
        names.setdefault(k, nm)
        reps.setdefault(k, who)
    rows = []
    for k in names:
        pools, act = lines.get(k, {}), active.get(k, {})
        got = sum(sum(p.values()) for p in pools.values())
        if not got and not got_top.get(k, 0):
            continue
        done, with_top = 0, {"line": 0, "net": 0}
        for fam, pool in pools.items():
            total = sum(pool.values())
            n = min(act.get(fam, 0), total)   # never more than the lines it took
            done += n
            have = sum(v for kind, v in pool.items() if kind not in (K_FREE, K_NOB))
            with_top["net" if fam == "net" else "line"] += int(round(n * have / total))
        due = with_top["line"] * float(x_line) + with_top["net"] * float(x_net)
        over = sum(act.values()) - done
        left, top = got - done, float(got_top.get(k, 0))
        money, c = left * float(price), float(com.get(k, 0))
        rows.append([k if str(k).isdigit() else "", names[k], reps[k], got, sum(act.values()), left, with_top["line"],
                     with_top["net"], due, top, top - due, money, top - due + money, c, top - due + money - c, over])
    cols = [T["office_no"], T["office_name"], "المندوب", M_GOT, M_ACT, M_LEFT, M_RU, M_NT, M_DUE, M_TOP, M_TOPLEFT, M_MONEY,
            M_SUM, COM, M_NET, M_OVER]
    return pd.DataFrame(rows, columns=cols).sort_values(M_NET, ascending=False, kind="stable").reset_index(drop=True)


@st.cache_data(show_spinner=False, max_entries=8)
def market_excel(table, by_rep, price, x_line, x_net):
    # the offices with formulas; the price of a line is in the sheet "السعر"
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as L
    wb = openpyxl.Workbook()
    ws, wr, wp = wb.active, wb.create_sheet("المندوبين"), wb.create_sheet("السعر")
    ws.title = "السوك"
    wp.append(["الصنف", "السعر"])
    for row in (["سعر الخط الباقي", price], ["تبب الخط المفعّل ريد ويوز", x_line], ["تبب الخط المفعّل نت", x_net]):
        wp.append(row)
    heads, ready = list(table.columns), {}
    col = {h: L(i + 1) for i, h in enumerate(heads)}
    ws.append(heads)
    end = len(table) + 2
    for n, row in enumerate(table.to_dict("records"), start=2):
        n_ = str(n)
        ws.append([excel_text(row[h]) for h in heads])
        for h, f in ((M_DUE, "=" + col[M_RU] + n_ + "*'السعر'!$B$3+" + col[M_NT] + n_ + "*'السعر'!$B$4"),
                     (M_NET, "=" + col[M_SUM] + n_ + "-" + col[COM] + n_),
                     (M_TOPLEFT, "=" + col[M_TOP] + n_ + "-" + col[M_DUE] + n_),
                     (M_MONEY, "=" + col[M_LEFT] + n_ + "*'السعر'!$B$2"),
                     (M_SUM, "=" + col[M_TOPLEFT] + n_ + "+" + col[M_MONEY] + n_)):
            ws[col[h] + n_] = f
            ready[col[h] + n_] = row[h]
    ws["A" + str(end)] = "المجموع"
    for h in heads:
        if pd.api.types.is_numeric_dtype(table[h]):
            ws[col[h] + str(end)] = "=SUM(" + col[h] + "2:" + col[h] + str(end - 1) + ")"
            ready[col[h] + str(end)] = table[h].sum()
    ws.auto_filter.ref = "A1:" + L(len(heads)) + str(end - 1)
    wr.append(list(by_rep.columns))
    for row in by_rep.to_dict("records"):
        wr.append([excel_text(v) for v in row.values()])
    thin = Side(style="thin", color="000000")
    for w in (ws, wr, wp):
        w.sheet_view.rightToLeft = True
        for line in w.iter_rows(min_row=1, max_row=w.max_row, max_col=w.max_column):
            for c in line:
                top = c.row == 1
                c.font = Font(size=FONT_SIZE, bold=top or (w is ws and c.row == end))
                c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                c.border = Border(left=thin, right=thin, top=thin, bottom=thin)
                color = YELLOW if c.column == 1 or (w is wp and not top) else GRAY_HEADER if top else GRAY_BODY
                c.fill = PatternFill("solid", start_color=color, end_color=color)
                if not top:
                    c.number_format = "#,##0"
        for i in range(1, w.max_column + 1):
            w.column_dimensions[L(i)].width = 20
        w.freeze_panes = "B2"
    wb.calculation.fullCalcOnLoad = True
    return save_with_results(wb, [ready, {}, {}])


def shop_rep_commissions(ctx):
    # {office: commissions} of the offices whose rep is "شوب": they are not in the accounts of the reps
    acc, com = ctx["acc_all"], ctx["com"]
    mine = acc[(acc["المندوب"].map(name_key) == "شوب") & (acc[BUY] == 0)]
    if not com or ctx["bundle_rows"] is None or len(mine) == 0:
        return {}
    base = office_base(mine, "الحساب", "_recv", {})
    acc = acc[office_keys(acc).isin(base.index)]
    lines = office_lines(acc)
    rows = ctx["bundle_rows"]
    rows = rows[rows["key"].isin(base.index)].reset_index(drop=True)
    if len(rows) == 0:
        return {}
    rows["kind"], _ = bundle_kinds(rows, lines)
    out = settlement(base, rows, com["rates"], com["cats"], com["free"], lines, "الحساب", fines=False)["out"]
    return dict(zip(out["رقم المكتب"], out[COM].astype(float)))


def market_page(ctx):
    st.title("السوك")
    top_box = st.container()
    file = st.file_uploader("تقرير الكوالتي (التفعيل). إذا ما رفعته، آخذ المفعّل من تقرير الباقات", key="quality_market")
    if ctx["acc_all"] is None:
        st.info("ارفع بالتبويب الأول ملف الوكلاء و" + TBB_OFF)
        return
    active = None
    if file is not None:
        sh = load_report(file, "الكوالتي")
        if sh is not None:
            active = quality_counts(pick_sheet(sh, "الكوالتي"))
            if active is None:
                st.error("ما عرفت تقرير الكوالتي. لازم نوع الخط بعمود B ورقم المكتب بعمود C")
                return
            st.caption("المفعّل من تقرير الكوالتي")
    if active is None:
        if ctx["bundle_rows"] is None:
            st.info("ارفع تقرير الكوالتي هنا، أو تقرير الباقات بالتبويب الأول، حتى أعرف المفعّل")
            return
        active = bundle_counts(ctx["bundle_rows"])
        st.caption("المفعّل من تقرير الباقات: كل خط مسوي باقة ينحسب مفعّل"
                   + ("" if ctx["bundle_rows"]["line"].notna().any()
                      else ". ما لقيت رقم الخط بالتقرير، فالخط المسوي باقتين ينحسب مرتين"))
    p1, p2, p3 = st.columns(3)
    x_line = p1.number_input("تبب الخط المفعّل: ريد ويوز", min_value=0, step=1000, value=15000, key="market_x_line")
    x_net = p2.number_input("تبب الخط المفعّل: نت", min_value=0, step=1000, value=10000, key="market_x_net")
    price = p3.number_input("سعر الخط الباقي بالسوك", min_value=0, step=250, value=2000, key="market_price")
    com = {}
    if ctx["rep_out"] is not None:
        com = {k: float(v) for k, v in zip(ctx["rep_out"]["رقم المكتب"], ctx["rep_out"][COM]) if v}
    com.update(shop_rep_commissions(ctx))
    if ctx["bundle_rows"] is None:
        st.warning("تقرير الباقات ما مرفوع بالتبويب الأول، فعمولات المكاتب صفر")
    table = market_table(ctx["acc_all"], active, com, price, x_line, x_net)
    if len(table) == 0:
        st.info("ماكو خطوط بملف المكاتب")
        return
    buys, shop = float(ctx["acc_all"][BUY].sum()), float(sum(ctx["shop_out"]))
    inside = float(table[M_TOP].sum())
    st.markdown("**التبب المستلم بملف المكاتب**")
    show_table(pd.DataFrame([["مجموع الملف", inside + buys + shop], ["ناقص الشراء", -buys], ["ناقص الشوب", -shop],
                             ["الداخل بالسوك", inside]], columns=["البيان", AMOUNT]), commas=True, name="market_check")
    sums = [M_GOT, M_ACT, M_LEFT, M_DUE, M_TOP, M_TOPLEFT, M_MONEY, M_SUM, COM, M_NET]
    by_rep = table.groupby("المندوب")[sums].sum()
    by_rep.insert(0, "عدد المكاتب", table.groupby("المندوب").size())
    by_rep = by_rep.sort_values(M_NET, ascending=False).reset_index()
    names = {n: (a + " - " + b if b else a) for n, (a, b) in enumerate(zip(table[T["office_name"]], table[T["office_no"]]))}
    c1, c2 = st.columns(2)
    who = c1.selectbox("المندوب", ["كل المندوبين"] + list(by_rep["المندوب"]), key="market_rep")
    rows = table if who == "كل المندوبين" else table[table["المندوب"] == who]
    pick = c2.selectbox("اكتب اسم المكتب أو رقمه", ["كل المكاتب"] + list(rows.index), key="market_office",
                        format_func=lambda n: names.get(n, n))
    if pick != "كل المكاتب":
        rows = rows.loc[[pick]]
    for part in (sums[:5], sums[5:]):
        for box, c in zip(st.columns(5), part):
            box.metric(c, "{:,.0f}".format(rows[c].sum()))
    st.caption("باقي التبب إلي = التبب المستلم مني − تبب المفعّل. إذا طلع بالناقص، معناها المكتب إله تبب بعد ما مستلمه منك. "
               "المجموع إلي = باقي التبب + الخطوط الباقية × " + "{:,}".format(int(price)) + ". الصافي إلي = المجموع − عمولات المكتب")
    away = sum(com.values()) - table[COM].sum()
    if away >= 1:
        st.caption("عمولات لمكاتب ما مستلمة خطوط بالملف، وما داخلة هنا: " + "{:,.0f}".format(away))
    over = rows[rows[M_OVER] > 0]
    if len(over):
        st.warning("مكاتب مفعلة أكثر من المستلم بهذا الملف (يمكن خطوط قديمة)، الزايد ما انحسب: "
                   + " ، ".join(a + " (" + str(int(b)) + ")" for a, b in zip(over[T["office_name"]].head(15), over[M_OVER])))
    show_table(rows.reset_index(drop=True), commas=True, name="market")
    if pick == "كل المكاتب" and who == "كل المندوبين":
        st.subheader("المجموع لكل مندوب")
        show_table(by_rep, commas=True, name="market_reps")
    with top_box:
        excel_button("⬇️ تنزيل السوك", market_excel(table, by_rep, price, x_line, x_net), "market_account.xlsx", "dl_market", True)


# ===== page "عمولات" (its tab is hidden now, call commission_page(page_data) in a tab to bring it back): offices that have a number in the received top-up file + prices of the bundles =====
try:
    PRICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "commission_prices.json")
except NameError:
    PRICES_FILE = "commission_prices.json"
COMM = "العمولة"
COMM_ONE = "عمولة الباقة الواحدة"


def load_prices():
    try:
        with open(PRICES_FILE, "r", encoding="utf-8") as f:
            return {str(k): float(v) for k, v in json.load(f).items()}
    except Exception:
        return {}


def save_prices(prices):
    try:
        with open(PRICES_FILE, "w", encoding="utf-8") as f:
            json.dump(prices, f, ensure_ascii=False)
        return True
    except Exception:
        return False


def commission_base(rec_p, bundle_df, agents_df):
    # one row per office number of the received file, with its bundle counts.
    # returns (table, bundle columns)
    r = rec_p[rec_p["key"].map(lambda k: isinstance(k, str) and k.isdigit())]
    names = dict(zip(agents_df["key"], agents_df[T["office_name"]]))
    reps = dict(zip(agents_df["key"], agents_df[T["rep"]]))
    got = r.groupby("key")["amount"].sum().round(2)
    out = pd.DataFrame({T["office_no"]: list(got.index), TBB_REC: got.values})
    out.insert(0, T["office_name"], out[T["office_no"]].map(names).fillna(T["unmatched"]))
    out.insert(2, T["rep"], out[T["office_no"]].map(reps).fillna("").astype(str))
    cols = []
    if bundle_df is not None and len(bundle_df) > 0:
        b = bundle_df.set_index(T["office_no"]).drop(columns=[T["office_name"], T["rep"]])
        b = b.reindex(out[T["office_no"]]).fillna(0).astype(int)
        cols = [c for c in b.columns if b[c].sum() > 0]
        for c in cols:
            out[c] = b[c].values
    return out, cols


def add_commission(base, cols, prices):
    out = base.copy()
    out["عدد الباقات"] = out[cols].sum(axis=1) if cols else 0
    out[COMM] = sum((out[c] * float(prices.get(c, 0) or 0) for c in cols), pd.Series(0.0, index=out.index))
    return out.sort_values([COMM, "عدد الباقات"], ascending=False, kind="stable").reset_index(drop=True)


def commission_page(ctx):
    st.title("عمولات")
    if ctx.get("rec") is None:
        st.info("ارفع ملف " + TBB_REC + " بالتبويب الأول حتى تطلع المكاتب هنا")
        return
    base, cols = commission_base(ctx["rec"], ctx.get("bundles"), ctx["agents"])
    no_num = int(len(ctx["rec"]) - ctx["rec"]["key"].map(lambda k: isinstance(k, str) and k.isdigit()).sum())
    if no_num:
        st.warning("صفوف ب" + TBB_REC + " بدون رقم مكتب وما دخلت هنا: " + str(no_num))
    if len(base) == 0:
        st.info("ما لقيت أرقام مكاتب بملف " + TBB_REC)
        return
    if ctx.get("bundles") is None:
        st.info("ارفع تقرير الباقات بالتبويب الأول حتى تنحسب العمولة")
    prices = {}
    if cols:
        st.subheader("أسعار العمولة")
        st.caption("اكتب عمولة كل باقة، والمجموع ينحسب مباشرة")
        if "comm_prices" not in st.session_state:
            st.session_state["comm_prices"] = load_prices()
        start = st.session_state["comm_prices"]
        table = pd.DataFrame({T["bundle_lbl"]: cols, "العدد": [int(base[c].sum()) for c in cols],
                              COMM_ONE: [float(start.get(c, 0)) for c in cols]})
        sig = str(abs(hash("|".join(cols))) % 10**8)
        edited = st.data_editor(
            table, hide_index=True, disabled=[T["bundle_lbl"], "العدد"], key="comm_edit_" + sig,
            column_config={COMM_ONE: st.column_config.NumberColumn(min_value=0, step=250, format="%d")},
        )
        prices = {c: float(v) if pd.notna(v) else 0.0 for c, v in zip(edited[T["bundle_lbl"]], edited[COMM_ONE])}
        saved = load_prices()
        if any(saved.get(c, 0) != v for c, v in prices.items()):
            saved.update(prices)
            if not save_prices(saved):
                st.caption("ما كدرت أحفظ الأسعار على السيرفر، تبقى للجلسة الحالية بس")
        zero = [c for c in cols if prices[c] == 0]
        if zero:
            st.warning("باقات بعدها بدون سعر (" + str(len(zero)) + "): " + " ، ".join(zero[:12]))
    result = add_commission(base, cols, prices)
    m1, m2, m3 = st.columns(3)
    m1.metric("عدد المكاتب", len(result))
    m2.metric("عدد الباقات", "{:,}".format(int(result["عدد الباقات"].sum())))
    m3.metric("مجموع العمولة", "{:,.0f}".format(result[COMM].sum()))
    show_table(result, commas=True)
    price_df = pd.DataFrame({T["bundle_lbl"]: cols, COMM_ONE: [prices[c] for c in cols]})
    excel_button("تحميل العمولات (إكسل)", format_excel(result, [("الأسعار", price_df)] if cols else None, first_name="عمولات", commas=True), "عمولات.xlsx", "dl_comm")


def main_page():
    # returns what the tab "عمولات" needs
    ctx = {"rec": None, "off": None, "cols": {}, "both": 0, "acc": None, "acc_all": None, "shop_out": [], "bundle_rows": None, "bundle_lost": None, "off_raw": None, "money": None, "com": None, "inv_out": None, "rep_out": None, "parts": None, "sample": None, "rec_all": None, "off_all": None, "period": "", "bundles": None, "agents": None}
    st.title("التقرير الرئيسي")

    c1, c2 = st.columns(2)
    with c1:
        agents_file = st.file_uploader(T["up_agents"], key="agents")
    with c2:
        bnd_file = st.file_uploader(T["up_bnd"], key="bnd")
    c5, c6 = st.columns(2)
    with c5:
        rec_file = st.file_uploader("ارفع ملف " + TBB_REC, key="tbb_rec")
    with c6:
        off_file = st.file_uploader("ارفع ملف " + TBB_OFF, key="tbb_off")

    if agents_file is None:
        st.info(T["q_required"])
    else:
        agents = None
        bnd = None
        tbb_rec = None
        tbb_off = None

        if agents_file is not None:
            with c1:
                sh = load_report(agents_file, T["agents"])
                if sh is not None:
                    agents = pick_sheet(sh, T["agents"])
        if bnd_file is not None:
            with c2:
                sh = load_report(bnd_file, T["bnd"])
                if sh is not None:
                    bnd = pick_sheet(sh, T["bnd"])
        if rec_file is not None:
            with c5:
                sh = load_report(rec_file, TBB_REC)
                if sh is not None:
                    tbb_rec = fix_header(pick_sheet(sh, TBB_REC, lambda x: name_key(x) == "رقم المكتب"))
        if off_file is not None:
            with c6:
                sh = load_report(off_file, TBB_OFF)
                if sh is not None:
                    ctx["off_raw"] = off_file.getvalue()
                    tbb_off = fix_header(pick_sheet(sh, TBB_OFF, is_received_head))

        if agents is not None:
            with st.expander(T["preview"]):
                if agents is not None:
                    st.write(T["agents"])
                    st.dataframe(agents.head(5))
                if bnd is not None:
                    st.write(T["bnd"])
                    st.dataframe(bnd.head(5))
                if tbb_rec is not None:
                    st.write(TBB_REC)
                    st.dataframe(tbb_rec.head(5))
                if tbb_off is not None:
                    st.write(TBB_OFF)
                    st.dataframe(tbb_off.head(5))

            set_office_alias(agents.iloc[:, 1])
            two = int((agents.iloc[:, 1].map(numbers_in).map(len) > 1).sum())
            if two:
                st.info("مكاتب عدها أكثر من رقم: " + str(two) + " (كل أرقامها تنحسب لنفس المكتب)")
            agents_df = simple_agents(agents)
            rec_rows = off_rows = None
            rec_dated = off_dated = False
            if tbb_rec is not None:
                cols = topup_columns(tbb_rec, TBB_REC, agents_df, REC_COLS)
                ctx["cols"][TBB_REC] = cols
                rec_dated = cols[2] is not None
            if tbb_off is not None:
                cols = topup_columns(tbb_off, TBB_OFF, agents_df, OFF_COLS)
                ctx["cols"][TBB_OFF] = cols
                if cols[1] is not None:
                    one = tbb_off.iloc[:, cols[1]]
                    ctx["sample"] = (str(tbb_off.columns[cols[1]]), one.dropna().astype(str).head(5).tolist())
                off_dated = cols[2] is not None
            rec_cols = ctx["cols"].get(TBB_REC)
            off_cols = ctx["cols"].get(TBB_OFF)
            linked = [df.iloc[:, c[0]] for df, c in ((tbb_off, off_cols), (tbb_rec, rec_cols))
                      if c is not None and c[0] is not None]
            if linked:
                set_office_alias(agents.iloc[:, 1], *linked)
                agents_df = simple_agents(agents)
            if rec_cols is not None and rec_cols[1] is not None:
                rec_rows = topup_rows(tbb_rec, rec_cols, agents_df, TBB_REC)
            if off_cols is not None and off_cols[0] is not None and off_cols[1] is not None:
                off_rows = topup_rows(tbb_off, off_cols, agents_df, TBB_OFF)
                if st.checkbox("مبالغ " + TBB_OFF + " مكتوبة بالآلاف (7000 = 7,000,000)", value=True, key="off_k"):
                    small = off_rows["amount"].abs() < THOUSANDS_LIMIT
                    off_rows.loc[small, "amount"] = off_rows.loc[small, "amount"] * 1000
                    gone = REMOVED.get(TBB_OFF)
                    if gone is not None:
                        tiny = gone["amount"].abs() < THOUSANDS_LIMIT
                        gone.loc[tiny, "amount"] = gone.loc[tiny, "amount"] * 1000
                    if (~small).any():
                        st.caption("مبالغ مكتوبة كاملة وما انضربت بألف: " + str(int((~small).sum())))

            rec_before = rec_rows
            if rec_rows is not None and off_rows is not None:
                rec_rows, off_rows, ctx["both"] = drop_purchases(rec_rows, off_rows)

            if rec_rows is not None:
                ctx["parts"] = received_parts(rec_before)
                show_parts(ctx["parts"])

            date_sets = []
            if off_rows is not None and off_dated:
                date_sets.append(off_rows["date"])
            if rec_rows is not None and rec_dated:
                date_sets.append(rec_rows["date"])
            period, period_name = (None, None)
            if date_sets:
                period, period_name = pick_period(pd.concat(date_sets, ignore_index=True), date_sets[0])
            blocked = bool(date_sets) and period is None

            if all(x is None for x in (bnd, tbb_rec, tbb_off)):
                st.info("ارفع أي ملف ثاني والنتيجة تطلع مباشرة")
            elif not blocked:
                try:
                    sheets = []
                    ctx["agents"] = agents_df
                    ctx["period"] = period_name or ""
                    ctx["rec_all"], ctx["off_all"] = rec_rows, off_rows
                    if bnd is not None:
                        bundle_df = compute(agents, bnd)
                        ctx["bundles"] = bundle_df
                        ctx["bundle_rows"] = BUNDLE_ROWS.get("rows") if bnd is not None else None
                        ctx["bundle_lost"] = BUNDLE_ROWS.get("no_office")
                        if bundle_df is not None:
                            sheets.append((T["bnd"], bundle_df))

                    received = sent = None
                    if rec_rows is not None:
                        rec_p = topup_in_period(rec_rows, rec_dated, period, TBB_REC)
                        ctx["rec"] = rec_p
                        received = float(rec_p["amount"].sum())
                    if off_rows is not None:
                        off_p = topup_in_period(off_rows, off_dated, period, TBB_OFF)
                        ctx["off"] = off_p
                        sent = float(off_p["amount"].sum())
                        if len(off_p) > 0:
                            sheets.append((TBB_OFF, topup_offices(off_p, agents_df)))
                    if received is not None or sent is not None:
                        st.subheader(TBB_SUM + (" - " + period_name if period_name else ""))
                        items = []
                        whole = [(nm, v) for nm, v, _ in ctx["parts"] or []]
                        if received is not None:
                            items.append(("استلام المكاتب من الشركة", received))
                        if sent is not None:
                            items.append(("المحوّل للمكاتب", sent))
                        if received is not None and sent is not None:
                            items.append(("الباقي عندك", received - sent))
                        for box, (nm, v) in zip(st.columns(len(items)), items):
                            box.metric(nm, "{:,.0f}".format(v))
                        sheets.append((TBB_SUM, pd.DataFrame(whole + items, columns=["البند", "المبلغ"])))

                    for name, df in sheets:
                        if name == TBB_SUM:
                            continue   # already shown as cards
                        st.subheader(name)
                        if len(df) > 0:
                            show_table(df, commas=name == TBB_OFF, name="bundles" if name == T["bnd"] else "offices_topup")
                        else:
                            st.info(T["bnd_empty"])
                    if sheets:
                        excel_button(T["download"], format_excel(sheets[0][1], sheets[1:], first_name=sheets[0][0], commas=True),
                                     report_file_name(), "dl_main")
                except Exception:
                    st.error(T["err"])
                    st.code(traceback.format_exc())
    return ctx


def forget_old_version():
    # a page that stayed open while the code was changed still holds the tables of the old code: start them again.
    # the uploaded files stay
    try:
        with open(os.path.abspath(__file__), "rb") as f:
            now = hashlib.md5(f.read()).hexdigest()
    except (NameError, OSError):
        return
    if st.session_state.get("code_version") != now:
        for k in list(st.session_state.keys()):
            if str(k).endswith("_start") or k in ("rep_prices", "item_own", "item_shown", "inv_shown"):
                del st.session_state[k]
        st.session_state["code_version"] = now


forget_old_version()
tab_main, tab_cmp, tab_rep, tab_inv, tab_comp, tab_market = st.tabs(
    ["التقرير الرئيسي", "المقارنة", "حسابات المندوبين", "حساب المستثمر", "صافي للشركة", "السوك"])
with tab_main:
    page_data = main_page()
with tab_cmp:
    compare_page(page_data)
with tab_rep:
    rep_page(page_data)
with tab_inv:
    investor_page(page_data)
with tab_comp:
    company_page(page_data)
with tab_market:
    market_page(page_data)
