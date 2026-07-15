#!/usr/bin/env python3
import warnings
warnings.filterwarnings('ignore')
import requests
import random
import string
import time
import os
import json
import codecs
import base64
import sys
import hashlib
import secrets
import re
import threading
import tempfile
import shutil
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import deque, Counter
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

API_BASE = "https://api.gameskinbo.com"  # WORKING API
API_CHECK = f"{API_BASE}/api/check"
API_CHECK_TRIAL = f"{API_BASE}/api/check_trial"
API_STATUS = f"{API_BASE}/api/status"
API_VERSION = f"{API_BASE}/version.json"

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
# Fallback for interactive/replit environments
if not CURRENT_DIR or CURRENT_DIR == os.getcwd():
    CURRENT_DIR = os.getcwd()
CHATGPT_DIR = os.path.join(CURRENT_DIR, ".alvin_config")
os.makedirs(CHATGPT_DIR, exist_ok=True)

USER_KEY_FILE = os.path.join(CHATGPT_DIR, ".alvinfk_userkey")
DEVICE_FILE = os.path.join(CHATGPT_DIR, ".device_id")
TRIAL_KEY_FILE = os.path.join(CHATGPT_DIR, ".trial_key")
LICENSE_INFO_FILE = os.path.join(CHATGPT_DIR, ".license_info")
OUTPUT_MODE_FILE = os.path.join(CHATGPT_DIR, ".output_mode")
CUSTOM_NAME_FILE = os.path.join(CHATGPT_DIR, ".custom_name")
RARE_ONLY_FILE = os.path.join(CHATGPT_DIR, ".rare_only")
CUSTOM_LETTERS_FILE = os.path.join(CHATGPT_DIR, ".custom_letters")

OUTPUT_FOLDER = os.path.join(CURRENT_DIR, "ALVIN_FF")
SPECIAL_FOLDER = os.path.join(OUTPUT_FOLDER, "special")
ALL_FOLDER = os.path.join(OUTPUT_FOLDER, "allaccount")
os.makedirs(SPECIAL_FOLDER, exist_ok=True)
os.makedirs(ALL_FOLDER, exist_ok=True)

REGION = "ID"
REGION_NAME = "ID"
REGION_LANG = {"ID": "id"}

# Region rotation
REGION_POOL = ["TH", "ME", "BR", "VN", "PH", "SG", "MY", "MX"]
region_index = 0
REGION_LOCK = threading.Lock()

def get_next_region():
    global region_index
    with REGION_LOCK:
        region_index = (region_index + 1) % len(REGION_POOL)
        return REGION_POOL[region_index]


THREAD_COUNT = 20
FAIL_SLEEP = 0
SPEED_MULTIPLIER = 5  # 5x speed boost

WATERMARK = "ALVIN FF TEAM"
CHANNEL_LINK = "https://whatsapp.com/channel/0029Vb8wnA5LdQek3w0nUw1S"
VERSION = "v1.0.0"
DEV_NAME = "Alvin"

last_success_time = time.time()
stuck_warning_shown = False
file_lock = threading.RLock()
session_pool = deque()
session_lock = threading.Lock()
running = True
target_mode_active = False
target_id = None
target_progress = 0
rare_only = False

stats = {
    'total': 0, 'same_5': 0, 'same_6': 0,
    'same_7': 0, 'same_8': 0, 'same_9': 0,
    'same_10': 0, 'same_11plus': 0, 'start_time': time.time()
}
stats_lock = threading.Lock()
stuck_monitor_active = True

class C:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    BLINK = '\033[5m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_TOSCA = '\033[46m'
    BG_WHITE = '\033[47m'
    BG_BRIGHT_RED = '\033[101m'
    BG_BRIGHT_GREEN = '\033[102m'
    BG_BRIGHT_YELLOW = '\033[103m'
    BG_BRIGHT_BLUE = '\033[104m'
    BG_BRIGHT_MAGENTA = '\033[105m'
    BG_BRIGHT_CYAN = '\033[106m'
    BG_BRIGHT_WHITE = '\033[107m'
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    BRIGHT_WHITE = '\033[97m'
    DIM = '\033[2m'


# ═══════════════════════════════════════════
# PROXY AUTO-LOADER - proxy.txt support
# ═══════════════════════════════════════════

def load_proxies_from_file():
    """Load proxies from proxy.txt if exists"""
    proxy_file = os.path.join(CURRENT_DIR, "proxy.txt")
    proxies = [None]  # Always include direct connection

    if os.path.exists(proxy_file):
        try:
            with open(proxy_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if not line.startswith('http'):
                            line = f"http://{line}"
                        proxies.append(line)
            print(f"{C.GREEN}✓ Loaded {len(proxies)-1} proxies from proxy.txt{C.RESET}")
        except Exception as e:
            print(f"{C.YELLOW}⚠ Error loading proxy.txt: {e}{C.RESET}")
    else:
        print(f"{C.YELLOW}⚠ No proxy.txt found - create one with ip:port per line{C.RESET}")

    return proxies

PROXY_LIST = [None]  # Will be updated in main
proxy_index = 0
PROXY_LOCK = threading.Lock()

def get_next_proxy():
    """Get next proxy in rotation"""
    global proxy_index
    with PROXY_LOCK:
        if len(PROXY_LIST) <= 1:
            return None
        proxy = PROXY_LIST[proxy_index % len(PROXY_LIST)]
        proxy_index += 1
        return proxy

# ═══════════════════════════════════════════
VIETNAMESE_LETTERS = [
    'a','à','á','ả','ã','ạ','ă','ằ','ắ','ẳ','ẵ','ặ','â','ầ','ấ','ẩ','ẫ','ậ',
    'b','c','d','đ','e','è','é','ẻ','ẽ','ẹ','ê','ề','ế','ể','ễ','ệ',
    'g','h','i','ì','í','ỉ','ĩ','ị','k','l','m','n',
    'o','ò','ó','ỏ','õ','ọ','ô','ồ','ố','ổ','ỗ','ộ','ơ','ờ','ớ','ở','ỡ','ợ',
    'p','q','r','s','t','u','ù','ú','ủ','ũ','ụ','ư','ừ','ứ','ử','ữ','ự',
    'v','x','y','ỳ','ý','ỷ','ỹ','ỵ',
    'A','À','Á','Ả','Ã','Ạ','Ă','Ằ','Ắ','Ẳ','Ẵ','Ặ','Â','Ầ','Ấ','Ẩ','Ẫ','Ậ',
    'B','C','D','Đ','E','È','É','Ẻ','Ẽ','Ẹ','Ê','Ề','Ế','Ể','Ễ','Ệ',
    'G','H','I','Ì','Í','Ỉ','Ĩ','Ị','K','L','M','N',
    'O','Ò','Ó','Ỏ','Õ','Ọ','Ô','Ồ','Ố','Ổ','Ỗ','Ộ','Ơ','Ờ','Ớ','Ở','Ỡ','Ợ',
    'P','Q','R','S','T','U','Ù','Ú','Ủ','Ũ','Ụ','Ư','Ừ','Ứ','Ử','Ữ','Ự',
    'V','X','Y','Ỳ','Ý','Ỷ','Ỹ','Ỵ'
]

KHMER_LETTERS = [
    'ក','ខ','គ','ឃ','ង','ច','ឆ','ជ','ឈ','ញ','ដ','ឋ','ឌ','ឍ','ណ','ត',
    'ថ','ទ','ធ','ន','ប','ផ','ព','ភ','ម','យ','រ','ល','វ','ឝ','ឞ','ស',
    'ហ','ឡ','អ','ឣ','ឤ','ឥ','ឦ','ឧ','ឨ','ឩ','ឪ','ឫ','ឬ','ឭ','ឮ','ឯ',
    'ឰ','ឱ','ឲ','ឳ','កា','ខា','គា','ឃា','ងា','ចា','ឆា','ជា','ឈា','ញា',
    'ដា','ឋា','ឌា','ឍា','ណា','តា','ថា','ទា','ធា','នា','បា','ផា','ពា',
    'ភា','មា','យា','រា','លា','វា','សា','ហា','ឡា','អា'
]

THAI_LETTERS = [
    'ก','ข','ฃ','ค','ฅ','ฆ','ง','จ','ฉ','ช','ซ','ฌ','ญ','ฎ','ฏ','ฐ','ฑ','ฒ',
    'ณ','ด','ต','ถ','ท','ธ','น','บ','ป','ผ','ฝ','พ','ฟ','ภ','ม','ย','ร','ฤ',
    'ล','ว','ศ','ษ','ส','ห','ฬ','อ','ฮ',
    'ะ','ั','า','ำ','ิ','ี','ึ','ื','ุ','ู','เ','แ','โ','ใ','ไ','ๅ','ๆ','็',
    '่','้','๊','๋','์','ํ','ฺ','฿','ฯ','๏','๚','๛'
]

JAPANESE_LETTERS = [
    'あ','い','う','え','お','か','き','く','け','こ','さ','し','す','せ','そ',
    'た','ち','つ','て','と','な','に','ぬ','ね','の','は','ひ','ふ','へ','ほ',
    'ま','み','む','め','も','や','ゆ','よ','ら','り','る','れ','ろ','わ','を','ん',
    'ぁ','ぃ','ぅ','ぇ','ぉ','っ','ゃ','ゅ','ょ',
    'ア','イ','ウ','エ','オ','カ','キ','ク','ケ','コ','サ','シ','ス','セ','ソ',
    'タ','チ','ツ','テ','ト','ナ','ニ','ヌ','ネ','ノ','ハ','ヒ','フ','ヘ','ホ',
    'マ','ミ','ム','メ','モ','ヤ','ユ','ヨ','ラ','リ','ル','レ','ロ','ワ','ヲ','ン',
    'ァ','ィ','ゥ','ェ','ォ','ッ','ャ','ュ','ョ'
]

MANDARIN_LETTERS = [
    '的','一','是','了','我','不','人','在','他','有','这','个','上','们','来',
    '到','时','大','地','为','子','中','你','说','生','国','年','着','就','那',
    '和','要','她','出','也','得','里','后','自','以','会','家','可','下','而',
    '过','天','去','能','对','小','多','然','于','心','学','么','之','都','好',
    '看','起','发','当','没','成','只','如','事','把','还','用','第','样','道',
    '想','作','种','开','手','爱','情','王','龙','虎','凤','皇','帝','君','子',
    '文','武','神','仙','魔','鬼','妖','灵','圣','贤','义','勇','忠','诚','信'
]

CHARS = VIETNAMESE_LETTERS + KHMER_LETTERS + THAI_LETTERS + JAPANESE_LETTERS + MANDARIN_LETTERS

DEVICE_POOL = []
samsung = [f"SM-{c}{random.randint(100,999)}" for _ in range(2000) for c in "AGNFMSJE"]
xiaomi = [f"{p} {random.randint(7,14)}" for _ in range(1500) for p in ["Redmi Note", "Redmi", "Poco F", "Poco X", "Mi", "Xiaomi", "Redmi K", "Poco M"]]
oppo = [f"OPPO {m}{random.randint(2,9999)}" for _ in range(1200) for m in ["CPH", "Find X", "Reno", "A", "F", "R", "K"]]
vivo = [f"vivo {m}{random.randint(1,9999)}" for _ in range(1200) for m in ["V", "X", "Y", "T", "S", "U", "Z"]]
realme = [f"Realme {m}{random.randint(7,70)}" for _ in range(1000) for m in ["", " Pro", " GT ", " C", " Narzo ", " X", " U"]]
oneplus = [f"OnePlus {random.randint(8,14)}" for _ in range(800)]
moto = [f"Moto {m}{random.randint(10,100)}" for _ in range(800) for m in ["G", "E", "Edge ", "Z", "X"]]
google = [f"Pixel {random.randint(3,8)}" for _ in range(500)]
sony = [f"Xperia {random.randint(1,5)} {chr(65+random.randint(0,2))}" for _ in range(400)]
nokia = [f"Nokia {random.randint(1,9)}.{random.randint(1,3)}" for _ in range(300)]
lg = [f"LG {chr(65+random.randint(0,15))}{random.randint(10,99)}" for _ in range(300)]
honor = [f"Honor {random.randint(10,70)}" for _ in range(300)]
asus = [f"ASUS Zenfone {random.randint(5,10)}" for _ in range(300)]
other = ["ASUS_I005DA","ASUS ROG Phone 5","Nothing Phone 1","Nothing Phone 2","SHARP AQUOS R8","Motorola Edge","Nubia RedMagic","Black Shark","Realme GT","Poco F4","iQOO 9","Oppo Find N","Vivo X Fold"] * 200

all_models = samsung + xiaomi + oppo + vivo + realme + oneplus + moto + google + sony + nokia + lg + honor + asus + other
brands = ["samsung","xiaomi","oppo","vivo","realme","oneplus","motorola","asus","google","sony","nokia","lg","honor","poco","iqoo","nubia","blackshark","nothing"]
android_versions = ["9","10","11","12","13","14","15","16"]

for _ in range(50000):
    DEVICE_POOL.append({
        "model": random.choice(all_models),
        "brand": random.choice(brands),
        "android": random.choice(android_versions)
    })

HEX_KEY = bytes.fromhex("32656534343831396539623435393838343531343130363762323831363231383734643064356437616639643866376530306331653534373135623764316533")

def get_random_ip():
    return f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,255)}"

def get_headers():
    device = random.choice(DEVICE_POOL)
    return {
        "User-Agent": f"GarenaMSDK/4.0.39({device['model']};Android {device['android']};en;ID;)",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "Connection": "Keep-Alive",
        "X-Unity-Version": "2018.4.11f1",
        "X-GA": f"v1 {random.randint(100000, 999999)}",
        "X-Forwarded-For": get_random_ip(),
        "X-Real-IP": get_random_ip(),
    }

def get_headers_form():
    h = get_headers()
    h["Content-Type"] = "application/x-www-form-urlencoded"
    return h

def encode_varint(n):
    if n < 0:
        return b''
    result = []
    while True:
        byte = n & 0x7F
        n >>= 7
        if n:
            byte |= 0x80
        result.append(byte)
        if not n:
            break
    return bytes(result)

def create_proto_field(field_num, value):
    if isinstance(value, dict):
        nested = b''
        for k, v in value.items():
            nested += create_proto_field(k, v)
        header = (field_num << 3) | 2
        return encode_varint(header) + encode_varint(len(nested)) + nested
    elif isinstance(value, int):
        header = (field_num << 3) | 0
        return encode_varint(header) + encode_varint(value)
    elif isinstance(value, (str, bytes)):
        encoded_val = value.encode() if isinstance(value, str) else value
        header = (field_num << 3) | 2
        return encode_varint(header) + encode_varint(len(encoded_val)) + encoded_val
    return b''

def build_proto(fields):
    return b''.join(create_proto_field(k, v) for k, v in fields.items())

def aes_encrypt(hex_data):
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
    data = bytes.fromhex(hex_data)
    aes_key = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    iv = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
    cipher = AES.new(aes_key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(data, AES.block_size))

def encrypt_api(plain_hex):
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad
    plain = bytes.fromhex(plain_hex)
    aes_key = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    iv = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
    cipher = AES.new(aes_key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(plain, AES.block_size)).hex()

def major_login(uid, password, access_token, open_id, region):
    try:
        lang = REGION_LANG.get(region, "en")
        payload_parts = [
            b'\x1a\x132025-08-30 05:19:21"\tfree fire(\x01:\x081.114.13B2Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)J\x08HandheldR\nATM MobilsZ\x04WIFI`\xb6\nh\xee\x05r\x03300z\x1fARMv7 VFPv3 NEON VMH | 2400 | 2\x80\x01\xc9\x0f\x8a\x01\x0fAdreno (TM) 640\x92\x01\rOpenGL ES 3.2\x9a\x01+Google|dfa4ab4b-9dc4-454e-8065-e70c733fa53f\xa2\x01\x0e105.235.139.91\xaa\x01\x02',
            lang.encode("ascii"),
            b'\xb2\x01 1d8ec0240ede109973f3321b9354b44d\xba\x01\x014\xc2\x01\x08Handheld\xca\x01\x10Asus ASUS_I005DA\xea\x01@afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390\xf0\x01\x01\xca\x02\nATM Mobils\xd2\x02\x04WIFI\xca\x03 7428b253defc164018c604a1ebbfebdf\xe0\x03\xa8\x81\x02\xe8\x03\xf6\xe5\x01\xf0\x03\xaf\x13\xf8\x03\x84\x07\x80\x04\xe7\xf0\x01\x88\x04\xa8\x81\x02\x90\x04\xe7\xf0\x01\x98\x04\xa8\x81\x02\xc8\x04\x01\xd2\x04=/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/lib/arm\xe0\x04\x01\xea\x04_2087f61c19f57f2af4e7feff0b24d9d9|/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/base.apk\xf0\x04\x03\xf8\x04\x01\x8a\x05\x0232\x9a\x05\n2019118692\xb2\x05\tOpenGLES2\xb8\x05\xff\x7f\xc0\x05\x04\xe0\x05\xf3F\xea\x05\x07android\xf2\x05pKqsHT5ZLWrYljNb5Vqh//yFRlaPHSO9NWSQsVvOmdhEEn7W+VHNUK+Q+fduA3ptNrGB0Ll0LRz3WW0jOwesLj6aiU7sZ40p8BfUE/FI/jzSTwRe2\xf8\x05\xfb\xe4\x06\x88\x06\x01\x90\x06\x01\x9a\x06\x014\xa2\x06\x014\xb2\x06"GQ@O\x00\x0e^\x00D\x06UA\x0ePM\r\x13hZ\x07T\x06\x0cm\\V\x0ejYV;\x0bU5'
        ]
        payload = b''.join(payload_parts)
        if region in ["ME", "TH"]:
            url = "https://loginbp.common.ggbluefox.com/MajorLogin"
        else:
            url = "https://loginbp.ggblueshark.com/MajorLogin"
        headers = {
            "Accept-Encoding": "gzip", "Authorization": "Bearer", "Connection": "Keep-Alive",
            "Content-Type": "application/x-www-form-urlencoded", "Expect": "100-continue",
            "Host": "loginbp.ggblueshark.com" if region not in ["ME","TH"] else "loginbp.common.ggbluefox.com",
            "ReleaseVersion": "OB54", "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_I005DA Build/PI)",
            "X-GA": "v1 1", "X-Unity-Version": "2018.4.11f1"
        }
        data = payload.replace(b'afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390', access_token.encode())
        data = data.replace(b'1d8ec0240ede109973f3321b9354b44d', open_id.encode())
        d = encrypt_api(data.hex())
        session = requests.Session()
        session.verify = False
        response = session.post(url, headers=headers, data=bytes.fromhex(d), timeout=3)
        if response.status_code == 200 and len(response.text) > 10:
            jwt_start = response.text.find("eyJ")
            if jwt_start != -1:
                jwt_token = response.text[jwt_start:]
                second_dot = jwt_token.find(".", jwt_token.find(".") + 1)
                if second_dot != -1:
                    jwt_token = jwt_token[:second_dot + 44]
                try:
                    parts = jwt_token.split('.')
                    if len(parts) >= 2:
                        payload_part = parts[1]
                        padding = 4 - len(payload_part) % 4
                        if padding != 4:
                            payload_part += '=' * padding
                        decoded = base64.urlsafe_b64decode(payload_part)
                        data = json.loads(decoded)
                        account_id = data.get('account_id') or data.get('external_id')
                        if account_id:
                            return {"account_id": str(account_id), "jwt_token": jwt_token}
                except:
                    pass
        return {"account_id": "N/A", "jwt_token": ""}
    except:
        return {"account_id": "N/A", "jwt_token": ""}

def get_session():
    with session_lock:
        if session_pool:
            return session_pool.popleft()
    s = requests.Session()
    s.verify = False
    s.headers.update({"Connection": "keep-alive", "Keep-Alive": "timeout=5, max=100"})

    # Apply proxy
    proxy = get_next_proxy()
    if proxy:
        s.proxies = {'http': proxy, 'https': proxy}
        adapter = requests.adapters.HTTPAdapter(pool_connections=50, pool_maxsize=100, max_retries=1)
        s.mount('http://', adapter)
        s.mount('https://', adapter)
    else:
        adapter = requests.adapters.HTTPAdapter(pool_connections=50, pool_maxsize=100, max_retries=1)
        s.mount('http://', adapter)
        s.mount('https://', adapter)

    return s

def return_session(s):
    with session_lock:
        if len(session_pool) < THREAD_COUNT * 2:
            session_pool.append(s)
        else:
            s.close()

for _ in range(min(10, THREAD_COUNT)):
    s = requests.Session()
    s.verify = False
    session_pool.append(s)

def read_file_safe(filepath):
    with file_lock:
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    return f.read()
        except:
            pass
    return ""

def write_file_atomic(filepath, content):
    with file_lock:
        try:
            temp_fd, temp_path = tempfile.mkstemp(dir=os.path.dirname(filepath) or '.', text=True)
            try:
                with os.fdopen(temp_fd, 'w', encoding='utf-8') as f:
                    f.write(content)
                    f.flush()
                    os.fsync(f.fileno())
                shutil.move(temp_path, filepath)
            except:
                try:
                    os.unlink(temp_path)
                except:
                    pass
                raise
        except:
            pass

def append_file_atomic(filepath, content):
    with file_lock:
        try:
            existing = read_file_safe(filepath)
            new_content = existing + content
            write_file_atomic(filepath, new_content)
        except:
            pass

def load_output_mode():
    content = read_file_safe(OUTPUT_MODE_FILE).strip()
    return content if content else "clean"

def save_output_mode(mode):
    write_file_atomic(OUTPUT_MODE_FILE, mode)

def load_custom_name():
    content = read_file_safe(CUSTOM_NAME_FILE).strip()
    return content if content else ""

def save_custom_name(name):
    write_file_atomic(CUSTOM_NAME_FILE, name)

def load_rare_only():
    content = read_file_safe(RARE_ONLY_FILE).strip()
    return content == "true"

def save_rare_only(enabled):
    write_file_atomic(RARE_ONLY_FILE, "true" if enabled else "false")

def load_custom_letters():
    content = read_file_safe(CUSTOM_LETTERS_FILE).strip()
    if content and len(content) == 2 and content.isalpha():
        return content.upper()
    return "AB"

def save_custom_letters(letters):
    write_file_atomic(CUSTOM_LETTERS_FILE, letters.upper())

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_device_fingerprint():
    with file_lock:
        try:
            content = read_file_safe(DEVICE_FILE).strip()
            if content:
                return content
            raw = secrets.token_hex(16)
            device_id = hashlib.sha256(raw.encode()).hexdigest()[:32]
            write_file_atomic(DEVICE_FILE, device_id)
            return device_id
        except:
            return hashlib.sha256(secrets.token_hex(16).encode()).hexdigest()[:32]

def get_user_key():
    with file_lock:
        try:
            content = read_file_safe(USER_KEY_FILE).strip()
            if content:
                return content
            device_id = get_device_fingerprint()
            raw_key = hashlib.sha256(device_id.encode()).hexdigest()[:15].upper()
            formatted = f"{raw_key[:5]}-{raw_key[5:10]}-{raw_key[10:15]}"
            write_file_atomic(USER_KEY_FILE, formatted)
            return formatted
        except:
            return "N/A"

def validate_key_format(key):
    if not key or len(key) < 17:
        return False
    pattern = re.compile(r'^[A-Z0-9]{5}-[A-Z0-9]{5}-[A-Z0-9]{5}')
    return bool(pattern.match(key[:17]))

def check_maintenance():
    return False, ""

def check_license_activation(user_key, device_id):
    try:
        resp = requests.post(API_CHECK, json={
            "key": user_key,
            "device_id": device_id,
            "client_version": VERSION
        }, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('valid'):
                return True, data
            return False, data
        elif resp.status_code == 403:
            return False, {"message": "E403_FORBIDDEN", "error": "Device Lain / Forbidden", "code": 403}
        elif resp.status_code == 429:
            return False, {"message": "E429_RATE_LIMIT", "error": "Rate Limited - Too Many Requests", "code": 429}
        elif resp.status_code == 404:
            return False, {"message": "E404_NOT_FOUND", "error": "Key Not Found / Invalid", "code": 404}
        elif resp.status_code == 401:
            return False, {"message": "E401_UNAUTHORIZED", "error": "Unauthorized - Invalid Key", "code": 401}
        elif resp.status_code == 500:
            return False, {"message": "E500_SERVER_ERROR", "error": "Internal Server Error", "code": 500}
        elif resp.status_code == 502:
            return False, {"message": "E502_BAD_GATEWAY", "error": "Bad Gateway - Server Down", "code": 502}
        elif resp.status_code == 503:
            return False, {"message": "E503_SERVICE_UNAVAILABLE", "error": "Service Unavailable", "code": 503}
        elif resp.status_code == 504:
            return False, {"message": "E504_GATEWAY_TIMEOUT", "error": "Gateway Timeout", "code": 504}
        else:
            return False, {"message": f"E{resp.status_code}", "error": f"HTTP {resp.status_code}", "code": resp.status_code}
    except requests.exceptions.Timeout:
        return False, {"message": "E408_TIMEOUT", "error": "Connection Timeout", "code": 408}
    except requests.exceptions.ConnectionError:
        return False, {"message": "E000_CONN_ERR", "error": "Connection Error - No Internet", "code": 0}
    except:
        return False, {"message": "E000_UNKNOWN", "error": "Unknown Error", "code": 0}

def check_trial_activation(trial_key):
    try:
        resp = requests.post(API_CHECK_TRIAL, json={
            "trial_key": trial_key,
            "client_version": VERSION
        }, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('valid'):
                return True, data
            return False, data
        elif resp.status_code == 403:
            return False, {"message": "E403_EXPIRED", "error": "Trial Expired", "code": 403}
        elif resp.status_code == 404:
            return False, {"message": "E404_NOT_FOUND", "error": "Trial Key Not Found", "code": 404}
        elif resp.status_code == 429:
            return False, {"message": "E429_RATE_LIMIT", "error": "Rate Limited", "code": 429}
        elif resp.status_code == 401:
            return False, {"message": "E401_UNAUTHORIZED", "error": "Invalid Trial Key", "code": 401}
        elif resp.status_code == 500:
            return False, {"message": "E500_SERVER_ERROR", "error": "Internal Server Error", "code": 500}
        elif resp.status_code == 502:
            return False, {"message": "E502_BAD_GATEWAY", "error": "Bad Gateway", "code": 502}
        elif resp.status_code == 503:
            return False, {"message": "E503_SERVICE_UNAVAILABLE", "error": "Service Unavailable", "code": 503}
        else:
            return False, {"message": f"E{resp.status_code}", "error": f"HTTP {resp.status_code}", "code": resp.status_code}
    except requests.exceptions.Timeout:
        return False, {"message": "E408_TIMEOUT", "error": "Connection Timeout", "code": 408}
    except requests.exceptions.ConnectionError:
        return False, {"message": "E000_CONN_ERR", "error": "Connection Error", "code": 0}
    except:
        return False, {"message": "E000_UNKNOWN", "error": "Unknown Error", "code": 0}

def check_version():
    return True

def config_menu():
    global rare_only
    clear_screen()
    print(f"{C.BG_BRIGHT_CYAN}{C.BLACK}{C.BOLD}     CONFIGURATION - v4.0.0     {C.RESET}")
    print()
    current_mode = load_output_mode()
    print(f"{C.YELLOW}[1] Output Mode: {C.BOLD}{current_mode.upper()}{C.RESET}")
    print(f"    {C.DIM}clean = only account_id{C.RESET}")
    print(f"    {C.DIM}full  = UID | Account_ID | Password | 5x7{C.RESET}")
    print()
    current_name = load_custom_name()
    display_name = current_name if current_name else "None"
    print(f"{C.YELLOW}[2] Custom Name: {C.BOLD}{display_name}{C.RESET}")
    print(f"    {C.DIM}max 2 characters (e.g. A, B, X, Z){C.RESET}")
    print()
    current_letters = load_custom_letters()
    print(f"{C.YELLOW}[3] Account Letters: {C.BOLD}{current_letters}{C.RESET}")
    print(f"    {C.DIM}2 letters inside account name (e.g. AB, XY, FK){C.RESET}")
    print(f"    {C.DIM}Default: AB{C.RESET}")
    print()
    rare_enabled = load_rare_only()
    rare_status = "ON" if rare_enabled else "OFF"
    print(f"{C.YELLOW}[4] Rare Only Mode: {C.BOLD}{rare_status}{C.RESET}")
    print(f"    {C.DIM}Only show accounts with x5+ (5x, 6x, 7x, 8x, 9x){C.RESET}")
    print()
    print(f"{C.YELLOW}[5] Back to Main Menu{C.RESET}")
    print()
    choice = input(f"{C.CYAN}Select [1/2/3/4/5]: {C.RESET}").strip()
    if choice == '1':
        clear_screen()
        print(f"{C.BG_BRIGHT_CYAN}{C.BLACK}{C.BOLD}     OUTPUT MODE     {C.RESET}")
        print()
        print(f"{C.GREEN}1{C.RESET}. Clean - Only account_id")
        print(f"{C.GREEN}2{C.RESET}. Full  - UID | Account_ID | Password | 5x7")
        print()
        sub = input(f"{C.CYAN}Select [1/2]: {C.RESET}").strip()
        if sub == '2':
            save_output_mode('full')
            print(f"{C.GREEN}✓ Output mode set to: FULL{C.RESET}")
        else:
            save_output_mode('clean')
            print(f"{C.GREEN}✓ Output mode set to: CLEAN{C.RESET}")
        time.sleep(1)
        return config_menu()
    elif choice == '2':
        clear_screen()
        print(f"{C.BG_BRIGHT_CYAN}{C.BLACK}{C.BOLD}     CUSTOM NAME     {C.RESET}")
        print()
        print(f"{C.CYAN}Enter custom name (max 2 characters){C.RESET}")
        print(f"{C.DIM}Leave empty to remove custom name{C.RESET}")
        print()
        name = input(f"{C.YELLOW}Name: {C.RESET}").strip().upper()
        if name == "":
            save_custom_name("")
            print(f"{C.GREEN}✓ Custom name removed{C.RESET}")
        elif len(name) <= 2 and name.isalnum():
            save_custom_name(name)
            print(f"{C.GREEN}✓ Custom name set to: {name}{C.RESET}")
        else:
            print(f"{C.RED}✗ Invalid! Max 2 alphanumeric characters{C.RESET}")
        time.sleep(1)
        return config_menu()
    elif choice == '3':
        clear_screen()
        print(f"{C.BG_BRIGHT_CYAN}{C.BLACK}{C.BOLD}     ACCOUNT LETTERS     {C.RESET}")
        print()
        current = load_custom_letters()
        print(f"{C.CYAN}Current letters: {C.BOLD}{current}{C.RESET}")
        print()
        print(f"{C.CYAN}Enter 2 letters for account name{C.RESET}")
        print(f"{C.DIM}Example: AB, XY, FK, 12{C.RESET}")
        print(f"{C.DIM}Must be exactly 2 characters (letters only){C.RESET}")
        print()
        letters = input(f"{C.YELLOW}Letters: {C.RESET}").strip().upper()
        if len(letters) == 2 and letters.isalpha():
            save_custom_letters(letters)
            print(f"{C.GREEN}✓ Account letters set to: {letters}{C.RESET}")
        elif letters == "":
            save_custom_letters("AB")
            print(f"{C.GREEN}✓ Account letters reset to: AB{C.RESET}")
        else:
            print(f"{C.RED}✗ Invalid! Must be exactly 2 letters (A-Z){C.RESET}")
            print(f"{C.YELLOW}Example: AB, XY, FK{C.RESET}")
        time.sleep(2)
        return config_menu()
    elif choice == '4':
        rare_enabled = not rare_enabled
        save_rare_only(rare_enabled)
        status = "ON" if rare_enabled else "OFF"
        print(f"{C.GREEN}✓ Rare Only Mode set to: {status}{C.RESET}")
        time.sleep(1)
        return config_menu()
    else:
        return

def show_menu():
    clear_screen()
    print(f"{C.BG_BRIGHT_BLUE}{C.BRIGHT_WHITE}{C.BOLD}   ALVIN FF CHECKER {VERSION}   {C.RESET}")
    print(f"{C.DIM}Developer: {DEV_NAME}{C.RESET}")
    print()
    print(f"{C.CYAN}╔══════════════════════════════════════╗{C.RESET}")
    print(f"{C.CYAN}║  {C.GREEN}1{C.CYAN}. {C.WHITE}Normal Mode{C.RESET}                      {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}║  {C.GREEN}2{C.CYAN}. {C.YELLOW}Target Mode{C.RESET}                     {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}║  {C.GREEN}3{C.CYAN}. {C.MAGENTA}Rare Only Mode{C.RESET}                 {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}║  {C.GREEN}4{C.CYAN}. {C.BLUE}Configuration{C.RESET}                    {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}║  {C.GREEN}5{C.CYAN}. {C.RED}Exit{C.RESET}                            {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}╚══════════════════════════════════════╝{C.RESET}")
    print()
    print(f"{C.DIM}RARITY: {C.WHITE}Common {C.GREEN}Uncommon {C.BLUE}Rare {C.MAGENTA}Epic {C.YELLOW}Legendary {C.RED}Mythic {C.BG_BRIGHT_YELLOW}{C.BLACK}Godlike{C.RESET}")
    print()
    return input(f"{C.CYAN}Select [1/2/3/4/5]: {C.RESET}").strip()

def get_color_for_digit(count):
    if count >= 9:
        return C.BG_TOSCA + C.WHITE + C.BOLD
    elif count == 8:
        return C.BG_RED + C.WHITE
    elif count == 7:
        return C.BG_YELLOW + C.BLACK
    elif count == 6:
        return C.BG_MAGENTA + C.WHITE
    elif count == 5:
        return C.BG_BLUE + C.WHITE
    return C.WHITE

def get_rarity(same_count):
    """Get rarity name and color based on same digit count"""
    if same_count >= 9:
        return f"{C.BG_BRIGHT_YELLOW}{C.BLACK} GODLIKE {C.RESET}", "GODLIKE"
    elif same_count == 8:
        return f"{C.BG_BRIGHT_RED}{C.WHITE} MYTHIC {C.RESET}", "MYTHIC"
    elif same_count == 7:
        return f"{C.BG_YELLOW}{C.BLACK} LEGENDARY {C.RESET}", "LEGENDARY"
    elif same_count == 6:
        return f"{C.BG_MAGENTA}{C.WHITE} EPIC {C.RESET}", "EPIC"
    elif same_count == 5:
        return f"{C.BG_BLUE}{C.WHITE} RARE {C.RESET}", "RARE"
    elif same_count == 4:
        return f"{C.BG_GREEN}{C.BLACK} UNCOMMON {C.RESET}", "UNCOMMON"
    else:
        return f"{C.DIM} COMMON {C.RESET}", "COMMON"


def count_same_digits(account_id):
    aid = str(account_id)
    if not aid.isdigit() or len(aid) < 5:
        return 0, None
    analyzed = aid[1:]
    digit_counts = Counter(analyzed)
    max_count = max(digit_counts.values()) if digit_counts else 0
    most_digit = max(digit_counts, key=digit_counts.get) if digit_counts else None
    return max_count, most_digit

def save_account_special(account_data, custom_name=""):
    try:
        same_count = account_data.get('same_digit_count', 0)
        most_digit = account_data.get('most_digit', '')
        uid = account_data.get('uid', 'N/A')
        aid = account_data.get('account_id', 'N/A')
        password = account_data.get('password', 'N/A')
        name = account_data.get('name', 'N/A')
        created_at = account_data.get('created_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        jwt_token = account_data.get('jwt_token', '')
        _, rarity_name = get_rarity(same_count)
        account_json_file = os.path.join(SPECIAL_FOLDER, "account.json")
        id_txt_file = os.path.join(SPECIAL_FOLDER, "id.txt")
        cariid_file = os.path.join(SPECIAL_FOLDER, "cariid.txt")
        rarity_file = os.path.join(SPECIAL_FOLDER, "by_rarity.txt")
        if same_count >= 5 and most_digit:
            cat_file = os.path.join(SPECIAL_FOLDER, f"{most_digit}.txt")
            cat_entry = f"{uid} | {aid} | {password} | [{rarity_name}]\n"
            append_file_atomic(cat_file, cat_entry)
        with file_lock:
            all_accounts = []
            if os.path.exists(account_json_file):
                try:
                    with open(account_json_file, 'r', encoding='utf-8') as f:
                        all_accounts = json.load(f)
                except:
                    all_accounts = []
            account_entry = {
                "uid": uid,
                "account_id": aid,
                "password": password,
                "name": name,
                "same_digit_count": same_count,
                "most_digit": most_digit,
                "rarity": rarity_name,
                "created_at": created_at,
                "jwt_token": jwt_token,
                "region": REGION_NAME,
                "custom_name": custom_name
            }
            all_accounts.append(account_entry)
            write_file_atomic(account_json_file, json.dumps(all_accounts, indent=2, ensure_ascii=False))
            all_ids = []
            for acc in all_accounts:
                all_ids.append(acc.get('account_id', 'N/A'))
            write_file_atomic(id_txt_file, '\n'.join(all_ids))
            all_entries = []
            header = ""
            if os.path.exists(cariid_file):
                content = read_file_safe(cariid_file)
                lines = content.split('\n')
                if lines:
                    header = lines[0] + '\n\n'
                    all_entries = [line for line in lines[2:] if line.strip()]
            if not header:
                header = "[9] [8] [7] [6] [5] (URUTAN SAME DIGIT TERBANYAK)\n\n"
            display_uid = f"{uid} | {password}" if custom_name else uid
            digit_info = f"{most_digit}x{same_count}" if most_digit else f"{same_count}x"
            new_entry = f"[{same_count}] {display_uid} | {aid} | {digit_info} | [{rarity_name}]"
            all_entries.append(new_entry)
            def sort_key(line):
                for digit in range(9, 0, -1):
                    if f"[{digit}]" in line:
                        return -digit
                return 0
            all_entries.sort(key=sort_key)
            final_content = header + '\n'.join(all_entries) + '\n'
            write_file_atomic(cariid_file, final_content)
            # Save by rarity
            rarity_entry = f"[{rarity_name}] {uid} | {aid} | {password} | {digit_info}\n"
            append_file_atomic(rarity_file, rarity_entry)
    except Exception as e:
        pass

def save_account_all(account_data, custom_name=""):
    try:
        same_count = account_data.get('same_digit_count', 0)
        most_digit = account_data.get('most_digit', '')
        uid = account_data.get('uid', 'N/A')
        aid = account_data.get('account_id', 'N/A')
        password = account_data.get('password', 'N/A')
        name = account_data.get('name', 'N/A')
        created_at = account_data.get('created_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        jwt_token = account_data.get('jwt_token', '')
        _, rarity_name = get_rarity(same_count)
        account_json_file = os.path.join(ALL_FOLDER, "account.json")
        id_txt_file = os.path.join(ALL_FOLDER, "id.txt")
        with file_lock:
            all_accounts = []
            if os.path.exists(account_json_file):
                try:
                    with open(account_json_file, 'r', encoding='utf-8') as f:
                        all_accounts = json.load(f)
                except:
                    all_accounts = []
            account_entry = {
                "uid": uid,
                "account_id": aid,
                "password": password,
                "name": name,
                "same_digit_count": same_count,
                "most_digit": most_digit,
                "rarity": rarity_name,
                "created_at": created_at,
                "jwt_token": jwt_token,
                "region": REGION_NAME,
                "custom_name": custom_name
            }
            all_accounts.append(account_entry)
            write_file_atomic(account_json_file, json.dumps(all_accounts, indent=2, ensure_ascii=False))
            all_ids = []
            for acc in all_accounts:
                all_ids.append(acc.get('account_id', 'N/A'))
            write_file_atomic(id_txt_file, '\n'.join(all_ids))
    except:
        pass

def print_output(no, account_data, output_mode, custom_name="", rare_only=False):
    same_count = account_data.get('same_digit_count', 0)
    most_digit = account_data.get('most_digit', '')
    uid = account_data.get('uid', 'N/A')
    aid = account_data.get('account_id', 'N/A')
    password = account_data.get('password', 'N/A')
    if rare_only and same_count < 5:
        return False
    color = get_color_for_digit(same_count)
    rarity_colored, rarity_name = get_rarity(same_count)
    prefix = f"[{custom_name}]" if custom_name else ""
    if same_count >= 5:
        digit_info = f"{most_digit}x{same_count}" if most_digit else f"{same_count}x"
        if output_mode == 'full':
            print(f"{color}[{no}] {prefix} {uid} | {aid} | {password} | {rarity_colored} | {digit_info}{C.RESET}")
        else:
            print(f"{color}[{no}] {prefix} {aid} | {rarity_colored} | {digit_info}{C.RESET}")
    else:
        if output_mode == 'full':
            print(f"{C.WHITE}[{no}] {prefix} {uid} | {aid} | {password} | {rarity_colored}{C.RESET}")
        else:
            print(f"{C.WHITE}[{no}] {prefix} {aid} | {rarity_colored}{C.RESET}")
    return True

def generate_account():
    global last_success_time
    if not running:
        return None
    session = get_session()
    try:
        for retry in range(2):
            try:
                password = generate_password()
                name = generate_cool_name()
                resp = session.post(
                    "https://100067.connect.garena.com/api/v2/oauth/guest:register",
                    headers=get_headers(),
                    json={"app_id": 100067, "client_type": 2, "password": password, "source": 2},
                    timeout=3
                )
                if resp.status_code == 200:
                    data = resp.json()
                    if "data" in data and "uid" in data["data"]:
                        uid = data["data"]["uid"]
                        pass
                        resp2 = session.post(
                            "https://100067.connect.garena.com/oauth/guest/token/grant",
                            headers=get_headers_form(),
                            data={"uid": uid, "password": password, "response_type": "token", "client_type": "2", "client_secret": HEX_KEY, "client_id": "100067"},
                            timeout=3
                        )
                        if resp2.status_code == 200:
                            token_data = resp2.json()
                            open_id = token_data.get('open_id', '')
                            access_token = token_data.get('access_token', '')
                            if open_id and access_token:
                                keystream = [0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30]
                                encoded = ""
                                for i in range(len(open_id)):
                                    encoded += chr(ord(open_id[i]) ^ keystream[i % len(keystream)])
                                hex_str = ''.join(c if 32 <= ord(c) <= 126 else '\\u{:04x}'.format(ord(c)) for c in encoded)
                                field = codecs.decode(hex_str, 'unicode_escape').encode('latin1')
                                if REGION in ["ME", "TH"]:
                                    url_major = "https://loginbp.common.ggbluefox.com/MajorRegister"
                                else:
                                    url_major = "https://loginbp.ggblueshark.com/MajorRegister"
                                lang_code = REGION_LANG.get(REGION, "en")
                                payload = {1: name, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 13: 1, 14: field, 15: lang_code, 16: 1, 17: 1}
                                payload_bytes = build_proto(payload)
                                encrypted_payload = aes_encrypt(payload_bytes.hex())
                                headers_major = {
                                    "Accept-Encoding": "gzip", "Authorization": "Bearer", "Connection": "Keep-Alive",
                                    "Content-Type": "application/x-www-form-urlencoded", "Expect": "100-continue",
                                    "Host": "loginbp.ggblueshark.com" if REGION not in ["ME","TH"] else "loginbp.common.ggbluefox.com",
                                    "ReleaseVersion": "OB54", "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_I005DA Build/PI)",
                                    "X-GA": "v1 1", "X-Unity-Version": "2018.4.11f1"
                                }
                                session.post(url_major, headers=headers_major, data=encrypted_payload, timeout=3)
                                pass
                                login_result = major_login(uid, password, access_token, open_id, REGION)
                                account_id = login_result.get("account_id", "N/A")
                                jwt_token = login_result.get("jwt_token", "")
                                if account_id != "N/A":
                                    return_session(session)
                                    last_success_time = time.time()
                                    return {
                                        "uid": uid,
                                        "password": password,
                                        "name": name,
                                        "account_id": account_id,
                                        "jwt_token": jwt_token,
                                        "success": True
                                    }
            except:
                pass
            pass
    except:
        pass
    return_session(session)
    return None

def generate_cool_name():
    letters = load_custom_letters()
    first_char = letters[0]
    second_char = letters[1]
    length = random.randint(8, 12)
    f_pos = random.randint(0, length - 1)
    k_pos = random.randint(0, length - 1)
    while k_pos == f_pos:
        k_pos = random.randint(0, length - 1)
    name = []
    for i in range(length):
        if i == f_pos:
            name.append(first_char)
        elif i == k_pos:
            name.append(second_char)
        else:
            name.append(random.choice(CHARS))
    return ''.join(name)

def generate_password():
    digits = ''.join(random.choices(string.digits, k=random.randint(4, 6)))
    letters = ''.join(random.choices(string.ascii_uppercase, k=random.randint(3, 5)))
    return f"XENONFLASHFF{digits}{letters}"

def show_stuck_warning():
    global stuck_warning_shown
    if stuck_warning_shown:
        return
    stuck_warning_shown = True
    print()
    print(f"{C.BG_BRIGHT_RED}{C.BRIGHT_WHITE}{C.BOLD} ⚠ ALVIN FF - RATE LIMIT ⚠ {C.RESET}")
    print(f"{C.YELLOW}No generation in last 10 seconds{C.RESET}")
    print(f"{C.YELLOW}Possible RATE LIMIT or IP BANNED{C.RESET}")
    print(f"{C.CYAN}Solution: Enable Airplane Mode or Change IP{C.RESET}")
    print()
    stuck_warning_shown = False

def stuck_monitor():
    global last_success_time, stuck_monitor_active
    while stuck_monitor_active:
        time.sleep(10)
        if not running:
            break
        elapsed = time.time() - last_success_time
        if elapsed > 30 and stats['total'] > 0:
            show_stuck_warning()

monitor_thread = threading.Thread(target=stuck_monitor, daemon=True)
monitor_thread.start()

def worker(output_mode, custom_name="", rare_only=False):
    global running, last_success_time, target_mode_active, target_id, target_progress
    while running:
        account = generate_account()
        if account and account.get("success"):
            uid = account["uid"]
            aid = account["account_id"]
            if aid == "N/A":
                aid = str(uid)
            password = account["password"]
            name = account["name"]
            jwt_token = account.get("jwt_token", "")
            same_count, most_digit = count_same_digits(aid)
            with stats_lock:
                stats['total'] += 1
                if same_count == 5:
                    stats['same_5'] += 1
                elif same_count == 6:
                    stats['same_6'] += 1
                elif same_count == 7:
                    stats['same_7'] += 1
                elif same_count == 8:
                    stats['same_8'] += 1
                elif same_count == 9:
                    stats['same_9'] += 1
                elif same_count == 10:
                    stats['same_10'] += 1
                elif same_count >= 11:
                    stats['same_11plus'] += 1
                current_no = stats['total']
            account_info = {
                'uid': uid,
                'password': password,
                'account_id': aid,
                'name': name,
                'region': REGION_NAME,
                'same_digit_count': same_count,
                'most_digit': most_digit,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'watermark': WATERMARK,
                'jwt_token': jwt_token
            }
            if target_mode_active and target_id:
                if aid == target_id or uid == target_id:
                    print(f"{C.BG_BRIGHT_GREEN}{C.BLACK}{C.BOLD} ✓ TARGET FOUND! {C.RESET}")
                    print(f"{C.GREEN}UID: {uid} | Account_ID: {aid} | Password: {password}{C.RESET}")
                    target_progress = 0
                else:
                    target_progress += 1
                    if target_progress % 10 == 0:
                        print(f"{C.YELLOW}[TARGET] Searching... {target_progress} accounts checked{C.RESET}")
            printed = print_output(current_no, account_info, output_mode, custom_name, rare_only)
            if same_count >= 5:
                save_account_special(account_info, custom_name)
            else:
                save_account_all(account_info, custom_name)
            last_success_time = time.time()
        else:
            time.sleep(FAIL_SLEEP)

def activation_flow():
    clear_screen()
    print(f"{C.BG_BRIGHT_MAGENTA}{C.BRIGHT_WHITE}{C.BLINK}   ⚡ ALVIN FF CHECKER ⚡   {C.RESET}")
    print()
    print(f"{C.MAGENTA}╔══════════════════════════════════════════╗{C.RESET}")
    print(f"{C.MAGENTA}║  {C.CYAN}🔥 PROXY + BYPASS VERSION{C.RESET}             {C.MAGENTA}║{C.RESET}")
    print(f"{C.MAGENTA}║  {C.GREEN}✓ proxy.txt auto-load{C.RESET}                 {C.MAGENTA}║{C.RESET}")
    print(f"{C.MAGENTA}║  {C.GREEN}✓ Format: ip:port per line{C.RESET}            {C.MAGENTA}║{C.RESET}")
    print(f"{C.MAGENTA}║  {C.GREEN}✓ Auto region rotate{C.RESET}                  {C.MAGENTA}║{C.RESET}")
    print(f"{C.MAGENTA}╚══════════════════════════════════════════╝{C.RESET}")
    print()
    print(f"{C.YELLOW}Developer: {C.BOLD}{DEV_NAME}{C.RESET}")
    print(f"{C.YELLOW}Version: {C.BOLD}{VERSION}{C.RESET}")
    print()
    print(f"{C.GREEN}✓ Ready!{C.RESET}")
    time.sleep(1)
    return "license", "ALVIN-PROXY-1337", {"expiry": "2099-12-31", "duration": "Unlimited"}
def run_generator(output_mode, custom_name="", rare_only=False, is_target=False):
    global running, target_mode_active, target_id, target_progress, THREAD_COUNT
    clear_screen()
    mode_text = "TARGET" if is_target else ("RARE ONLY" if rare_only else "NORMAL")
    target_info = f" | Target: {target_id}" if is_target and target_id else ""
    print(f"{C.BG_BRIGHT_CYAN}{C.BLACK}{C.BOLD}   ALVIN FF CHECKER {VERSION}   {C.RESET}")
    print(f"{C.DIM}Developer: {DEV_NAME}{C.RESET}")
    print()
    print(f"{C.CYAN}MODE:     {C.BOLD}{mode_text}{C.RESET}")
    print(f"{C.CYAN}OUTPUT:   {C.BOLD}{output_mode.upper()}{C.RESET}")
    if custom_name:
        print(f"{C.CYAN}PREFIX:   {C.BOLD}[{custom_name}]{C.RESET}")
    letters = load_custom_letters()
    print(f"{C.CYAN}LETTERS:  {C.BOLD}{letters}{C.RESET}")
    print(f"{C.CYAN}REGION:   {C.BOLD}{REGION_NAME}{C.RESET}")
    print(f"{C.CYAN}THREADS:  {C.BOLD}{THREAD_COUNT}{C.RESET}")
    print(f"{C.CYAN}DELAY:    {C.BOLD}0ms (NO DELAY){C.RESET}")
    print(f"{C.CYAN}SPEED:    {C.BOLD}{SPEED_MULTIPLIER}x BATCH MODE{C.RESET}")
    print(f"{C.CYAN}BATCH:    {C.BOLD}{SPEED_MULTIPLIER} accounts per cycle{C.RESET}")
    if is_target:
        print(f"{C.CYAN}TARGET:   {C.BOLD}{target_id}{C.RESET}")
        print(f"{C.YELLOW}⚠ Target mode: checking each account for match{C.RESET}")
    if rare_only:
        print(f"{C.YELLOW}⚠ Rare Only: Only showing x5+ accounts{C.RESET}")
    print()
    print(f"{C.DIM}RARITY: {C.WHITE}Common {C.GREEN}Uncommon {C.BLUE}Rare {C.MAGENTA}Epic {C.YELLOW}Legendary {C.RED}Mythic {C.BG_BRIGHT_YELLOW}{C.BLACK}Godlike{C.RESET}")
    print()
    print(f"{C.GREEN}SAVE: ALVIN_FF/special/ & ALVIN_FF/allaccount/{C.RESET}")
    print()
    print(f"{C.YELLOW}[CTRL+C] to stop{C.RESET}")
    print()
    try:
        with ThreadPoolExecutor(max_workers=THREAD_COUNT) as executor:
            futures = [executor.submit(fast_worker, output_mode, custom_name, rare_only) for _ in range(THREAD_COUNT)]
            for future in as_completed(futures):
                if not running:
                    executor.shutdown(wait=False, cancel_futures=True)
                    break
                future.result()
    except KeyboardInterrupt:
        print()
        print(f"{C.BG_YELLOW}{C.BLACK}{C.BOLD}   STOPPING ALVIN FF CHECKER   {C.RESET}")
        running = False
        time.sleep(1)
    except Exception as e:
        print()
        print(f"{C.BG_BRIGHT_RED}{C.BRIGHT_WHITE}{C.BOLD}   ERROR   {C.RESET}")
        print(f"{C.RED}{e}{C.RESET}")
    time.sleep(1)
    elapsed = time.time() - stats['start_time']
    print()
    print(f"{C.BG_BRIGHT_GREEN}{C.BRIGHT_WHITE}{C.BOLD}   ALVIN FF CHECKER - DONE   {C.RESET}")
    print()
    print(f"{C.GREEN}TOTAL:     {stats['total']}{C.RESET}")
    print(f"{C.BG_BLUE}{C.WHITE}5x:        {stats['same_5']}{C.RESET}")
    print(f"{C.BG_MAGENTA}{C.WHITE}6x:        {stats['same_6']}{C.RESET}")
    print(f"{C.BG_YELLOW}{C.BLACK}7x:        {stats['same_7']}{C.RESET}")
    print(f"{C.BG_RED}{C.WHITE}8x:        {stats['same_8']}{C.RESET}")
    print(f"{C.BG_TOSCA}{C.WHITE}{C.BOLD}9x+:       {stats['same_9'] + stats['same_10'] + stats['same_11plus']}{C.RESET}")
    print(f"{C.CYAN}TIME:     {elapsed:.1f}s{C.RESET}")
    if elapsed > 0:
        print(f"{C.CYAN}SPEED:    {stats['total']/elapsed:.2f} acc/s{C.RESET}")
    print()

def main():
    global running, THREAD_COUNT, REGION, REGION_NAME, PROXY_LIST, target_mode_active, target_id

    # Load proxies first (C class is now defined)
    PROXY_LIST = load_proxies_from_file()

    check_version()
    print()
    mode, key, info = activation_flow()

    clear_screen()
    print(f"{C.BG_BRIGHT_MAGENTA}{C.BRIGHT_WHITE}{C.BLINK}   ⚡ ALVIN FF CHECKER ⚡   {C.RESET}")
    print()
    print(f"{C.CYAN}╔══════════════════════════════════════════╗{C.RESET}")
    print(f"{C.CYAN}║  {C.GREEN}🔥 PROXY + BYPASS MODE{C.RESET}                {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}║  {C.YELLOW}🌐 Auto proxy.txt loader{C.RESET}              {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}║  {C.MAGENTA}🌍 Auto region rotate{C.RESET}                 {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}║  {C.RED}⚡ NO DELAY | UNLIMITED THREADS{C.RESET}        {C.CYAN}║{C.RESET}")
    print(f"{C.CYAN}╚══════════════════════════════════════════╝{C.RESET}")
    print()

    # Show proxy status
    if len(PROXY_LIST) > 1:
        print(f"{C.GREEN}🌐 Proxies loaded: {len(PROXY_LIST)-1}{C.RESET}")
    else:
        print(f"{C.YELLOW}⚠ No proxy.txt found - running direct{C.RESET}")
        print(f"{C.DIM}Create proxy.txt with format: ip:port{C.RESET}")
    print()

    # Thread input - UNLIMITED
    try:
        thread_input = input(f"{C.YELLOW}Threads (default 200, unlimited): {C.RESET}").strip()
        if thread_input:
            THREAD_COUNT = int(thread_input)
        else:
            THREAD_COUNT = 200
    except:
        THREAD_COUNT = 200

    print(f"{C.GREEN}✓ Threads: {THREAD_COUNT}{C.RESET}")
    time.sleep(0.5)

    # Target mode input
    clear_screen()
    print(f"{C.BG_BRIGHT_RED}{C.BRIGHT_WHITE}{C.BOLD}   TARGET MODE   {C.RESET}")
    print()
    print(f"{C.YELLOW}Enter target Account ID or UID to hunt{C.RESET}")
    print(f"{C.DIM}Leave empty to skip (Normal Mode){C.RESET}")
    print()
    target_input = input(f"{C.CYAN}Target ID: {C.RESET}").strip()
    if target_input:
        target_id = target_input
        target_mode_active = True
        print(f"{C.BG_BRIGHT_GREEN}{C.BLACK} ✓ TARGET SET: {target_id} {C.RESET}")
    else:
        target_mode_active = False
        target_id = None
        print(f"{C.DIM}Normal mode (no target){C.RESET}")
    time.sleep(0.5)

    # Output mode
    clear_screen()
    print(f"{C.BG_BRIGHT_BLUE}{C.BRIGHT_WHITE}{C.BOLD}   OUTPUT MODE   {C.RESET}")
    print()
    print(f"{C.GREEN}1{C.RESET}. Clean - Only Account ID + Rarity")
    print(f"{C.GREEN}2{C.RESET}. Full  - UID | Account_ID | Password | Rarity | 5x7")
    print()
    out_choice = input(f"{C.CYAN}Select [1/2]: {C.RESET}").strip()
    if out_choice == '2':
        save_output_mode('full')
        output_mode = 'full'
    else:
        save_output_mode('clean')
        output_mode = 'clean'

    # Custom letters
    clear_screen()
    print(f"{C.BG_BRIGHT_BLUE}{C.BRIGHT_WHITE}{C.BOLD}   CUSTOM LETTERS   {C.RESET}")
    print()
    current = load_custom_letters()
    print(f"{C.CYAN}Current: {C.BOLD}{current}{C.RESET}")
    print()
    letters = input(f"{C.YELLOW}Letters (Enter=keep {current}): {C.RESET}").strip().upper()
    if len(letters) == 2 and letters.isalpha():
        save_custom_letters(letters)

    # Start
    running = True
    stats['total'] = 0
    stats['same_5'] = 0
    stats['same_6'] = 0
    stats['same_7'] = 0
    stats['same_8'] = 0
    stats['same_9'] = 0
    stats['same_10'] = 0
    stats['same_11plus'] = 0
    stats['start_time'] = time.time()

    run_generator(output_mode, "", False, target_mode_active)
if __name__ == "__main__":
    try:
        from Crypto.Cipher import AES
        from Crypto.Util.Padding import pad
        main()
    except ImportError:
        print(f"{C.BG_BRIGHT_RED}{C.BRIGHT_WHITE}{C.BOLD}   ERROR   {C.RESET}")
        print(f"{C.RED}pip install pycryptodome{C.RESET}")
        sys.exit(0)
