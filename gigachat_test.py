#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from dotenv import load_dotenv
load_dotenv(override=True)
import requests, uuid

import os
AUTH_KEY = os.getenv("GIGACHAT_AUTH_KEY", "")
SCOPE = "GIGACHAT_API_PERS"

r = requests.post(
    "https://ngw.devices.sberbank.ru:9443/api/v2/oauth",
    headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "RqUID": str(uuid.uuid4()),
        "Authorization": f"Basic {AUTH_KEY.strip()}",
    },
    data={"scope": SCOPE},
    timeout=30,
)
print("oauth status:", r.status_code)
print("resp:", r.text[:300])
