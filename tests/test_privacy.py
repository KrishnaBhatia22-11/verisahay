"""The privacy mask. Every number, address and code here is made up."""

import time

import pytest

from app import privacy
from app.contacts import ALL_CONTACTS
from app.privacy import mask

# (message, what the mask must return). Numbers are built from simple patterns, not from real people.
HIDDEN = [
    # phone numbers
    ("call me on 9876543210", "call me on [PHONE]"),
    ("+91 98765 43210", "+[PHONE]"),
    ("+91-9876543210 pe call karo", "+[PHONE] pe call karo"),
    ("0 98765 43210", "[PHONE]"),
    ("09876543210", "[PHONE]"),
    ("919876543210", "[PHONE]"),
    ("98765-43210", "[PHONE]"),
    ("987-654-3210", "[PHONE]"),
    ("(98765) 43210", "([PHONE]"),
    ("9 8 7 6 5 4 3 2 1 0", "[PHONE]"),
    ("9.8.7.6.5.4.3.2.1.0", "[PHONE]"),
    ("9, 8, 7, 6, 5, 4, 3, 2, 1, 0", "[PHONE]"),
    ("98 76 54 32 10", "[PHONE]"),
    ("९८७६५४३२१०", "[PHONE]"),
    ("मेरा नंबर ९८७६५ ४३२१० है", "मेरा नंबर [PHONE] है"),
    ("98७६५ 4३2१0", "[PHONE]"),
    ("９８７６５４３２１０", "[PHONE]"),
    ("9876\u200b543\u200b210", "[PHONE]"),
    ("9️⃣8️⃣7️⃣6️⃣5️⃣4️⃣3️⃣2️⃣1️⃣0️⃣", "[PHONE]"),
    ("98765O4321", "[PHONE]"),
    ("nine eight seven six five four three two one zero", "[PHONE]"),
    ("Nine Eight Seven 6 5 4 three two one zero", "[PHONE]"),
    ("nau aath saat chhe paanch chaar teen do ek shunya", "[PHONE]"),
    ("नौ आठ सात छह पांच चार तीन दो एक शून्य", "[PHONE]"),
    ("double nine eight seven six five four three two one", "[PHONE]"),
    ("ninety eight seventy six fifty four thirty two ten", "[PHONE]"),
    ("98765 and 43210", "[PHONE]"),
    ("98765 phir 43210", "[PHONE]"),
    ("९८७६५ और ४३२१०", "[PHONE]"),
    ("98765 dash 43210", "[PHONE]"),
    ("98765\n43210", "[PHONE]"),
    ("ph9876543210", "ph[PHONE]"),
    ("9876543210/9123456780", "[PHONE]/[PHONE]"),
    ("9876543210, 9123456780", "[PHONE], [PHONE]"),
    ("9876543210 9123456780", "[PHONE] [PHONE]"),
    ("call 112 or 9876543210", "call 112 or [PHONE]"),
    ("112 98765 43210", "112 [PHONE]"),
    ("1930 9876543210", "1930 [PHONE]"),
    ("9876543210 pe 500 rupees bheje", "[PHONE] pe 500 rupees bheje"),
    ("9876543210 rupees", "[PHONE] rupees"),
    ("98765 43210 rs", "[PHONE] rs"),
    ("0124-2345678 ghar ka number", "[NUMBER] ghar ka number"),
    ("he is 45, number 9876543210", "he is 45, number [PHONE]"),
    # Aadhaar
    ("aadhaar 2345 6789 0123", "aadhaar [AADHAAR]"),
    ("234567890123", "[AADHAAR]"),
    ("2345-6789-0123", "[AADHAAR]"),
    ("मेरा आधार २३४५ ६७८९ ०१२३ है", "मेरा आधार [AADHAAR] है"),
    ("two three four five six seven eight nine zero one two three", "[AADHAAR]"),
    ("2345 6789 and 0123", "[AADHAAR]"),
    ("2345 1930 0123", "[AADHAAR]"),
    # cards and accounts
    ("4111 1111 1111 1111", "[CARD]"),
    ("4111-1111-1111-1111", "[CARD]"),
    ("card number 5555555555554444 hai", "card number [CARD] hai"),
    ("378282246310005", "[CARD]"),
    ("४१११ ११११ ११११ ११११", "[CARD]"),
    ("account number 12345678901", "account number [ACCOUNT]"),
    ("a/c no. 001234567890", "a/c no. [ACCOUNT]"),
    ("mera khata 1234567 hai", "mera khata [ACCOUNT] hai"),
    ("खाता नंबर १२३४५६७८९०१ है", "खाता नंबर [ACCOUNT] है"),
    ("account 50100 98765 43210", "account [ACCOUNT]"),
    ("acc: 000123456789", "acc: [ACCOUNT]"),
    ("transaction 123456789012345678", "transaction [NUMBER]"),
    ("100200300400", "[NUMBER]"),
    # PAN
    ("PAN ABCPE1234F", "PAN [PAN]"),
    ("abcpe1234f", "[PAN]"),
    ("my pan is abcpe 1234 f", "my pan is [PAN]"),
    ("ABCPE 1234 F", "[PAN]"),
    ("ABCPE-1234-F", "[PAN]"),
    ("A B C P E 1 2 3 4 F", "[PAN]"),
    ("ABCPE१२३४F", "[PAN]"),
    ("पैन ABCPE1234F है", "पैन [PAN] है"),
    # IFSC
    ("ifsc SBIN0001234", "ifsc [IFSC]"),
    ("sbin0001234", "[IFSC]"),
    ("HDFC 0001234", "[IFSC]"),
    ("HDFC0ABC123", "[IFSC]"),
    ("IFSC: ICIC०००१२३४", "IFSC: [IFSC]"),
    # UPI
    ("send to ravi@okaxis", "send to [UPI]"),
    ("ravi.kumar-1@ybl ko bheja", "[UPI] ko bheja"),
    ("9876543210@paytm", "[UPI]"),
    ("ravi @ okaxis", "[UPI]"),
    ("RAVI@UPI", "[UPI]"),
    ("९८७६५४३२१०@ybl", "[UPI]"),
    ("upi id abc@xyzbank hai", "upi id [UPI] hai"),
    # email
    ("mail a.b+c@example.com now", "mail [EMAIL] now"),
    ("A.B@EXAMPLE.CO.IN", "[EMAIL]"),
    ("ravi at gmail dot com", "[EMAIL]"),
    ("ravi (at) gmail (dot) com", "[EMAIL]"),
    ("ravi dot kumar at gmail dot com", "[EMAIL]"),
    ("ravi @ example.com", "[EMAIL]"),
    ("ｒａｖｉ@example.com", "[EMAIL]"),
    # OTP, PIN and CVV
    ("otp 482913", "otp [OTP]"),
    ("OTP is 4829", "OTP is [OTP]"),
    ("482913 is my otp", "[OTP] is my otp"),
    ("maine otp 4 8 2 9 1 3 bata diya", "maine otp [OTP] bata diya"),
    ("ओटीपी ४८२९१३ है", "ओटीपी [OTP] है"),
    ("otp number: 482-913", "otp number: [OTP]"),
    ("verification code 77120", "verification code [OTP]"),
    ("my atm pin is 4821", "my atm pin is [OTP]"),
    ("cvv 123", "cvv [OTP]"),
    ("otp four eight two nine", "otp [OTP]"),
    ("one time password 482913", "one time password [OTP]"),
    ("482913 wala otp de diya", "[OTP] wala otp de diya"),
    # vehicles
    ("car HR26DK8337", "car [VEHICLE]"),
    ("HR 26 DK 8337", "[VEHICLE]"),
    ("hr-26-dk-8337 ne thoka", "[VEHICLE] ne thoka"),
    ("DL 1C AB 1234", "[VEHICLE]"),
    ("dl1cab1234", "[VEHICLE]"),
    ("UP 32 A 1", "[VEHICLE]"),
    ("एचआर 26 डीके 8337", "[VEHICLE]"),
    ("HR२६DK८३३७", "[VEHICLE]"),
    ("22 BH 1234 AA", "[VEHICLE]"),
    ("22bh1234aa", "[VEHICLE]"),
    # found by hand after the first version
    ("98765, 43210", "[PHONE]"),
    ("98765 | 43210", "[PHONE]"),
    ("98765        43210", "[PHONE]"),
    ("hr26 dk 8337 ne thok diya", "[VEHICLE] ne thok diya"),
    ("white swift dl 8 c ab 1234", "white swift [VEHICLE]"),
    ("otp maanga 482913", "otp maanga [OTP]"),
    ("maine otp usko de diya 4829", "maine otp usko de diya [OTP]"),
    ("PIN: 4821", "PIN: [OTP]"),
    ("pin 4821 bata diya", "pin [OTP] bata diya"),
    ("passport A1234567", "passport [ID]"),
    ("voter id ABC1234567", "voter id [ID]"),
    # several at once
    ("ravi@okaxis, 9876543210, SBIN0001234", "[UPI], [PHONE], [IFSC]"),
    ("otp 482913, account 12345678901", "otp [OTP], account [ACCOUNT]"),
]
KEPT = [
    # helplines
    *[f"call {contact.number} now" for contact in ALL_CONTACTS],
    "112", "११२", "1 1 2", "112, 1930, 1098", "112/102", "112 1930 14416 15100", "1930 par call kiya", "एक एक दो", "112 112 112",
    "one one two", "112 ya 181 ya 1098", "112 1098",
    # amounts
    "5000 rupees gone", "Rs 50000", "Rs. 1,50,000", "₹12,34,567", "₹ 12,34,56,789", "2 lakh 50 hazaar", "50000 kat gaye", "1500000 rupaye",
    "5000, 2000, 3000", "50000 aur 20000", "70000 aur 20000", "५०००० रुपये", "10k", "1.5 lakh", "two thousand rupees", "INR 99999",
    "otp ke baad 5000 kat gaye", "25000 rs account se gaye", "account se 50000 kat gaye", "paanch hazaar", "$1,000,000",
    # ages, times and dates
    "he is 45 years old", "72 saal ke dada", "at 10:30 pm", "10.30 baje", "12/05/2024", "12-05-2024 10:30", "2024-05-12", "5 baje 10 log the",
    "2019 2020 2021", "since 1998", "15 august 1947", "24/7", "20 minutes ago", "3 din se", "bp 140/90", "sugar 40 hai", "fever 103.5",
    "do din pehle 3 baje", "12.05.2024", "9 to 5",
    # other numbers
    "bus 21", "room 204", "10 people hurt", "NH 48 par accident", "km 112 on nh 44", "sector 29", "section 498", "5-6 log", "2 2 3", "pin code 122001",
    "100 200 300", "flat 1204, tower 7", "28.4595, 77.0266", "1st floor", "covid19", "iphone 15 128gb", "3 4 baar", "87 percent",
    "otp diya aur 4999 kat gaye", "otp ke baad 24999 rupees gaye", "75000, 62500", "hr 10 am 2000", "otp 112", "otp maanga 2 baar",
    "fir 123/2024", "time 1030 to 1130", "1,50,000 aur 2,00,000", "150000 200000 gaye", "pehle 50000 phir 25000 phir 13500",
    # words that look close
    "I do one thing", "do ek kaam karo", "meet me at home", "meet me @ home", "look at 5 dot points", "follow @ravi on insta", "total 5000 h",
    "spent 1000 a day", "as 10 am 2000 people came", "up 10 or 2000", "teen log", "nau baje", "नौ बजे", "ek do din", "the pan is hot", "code of conduct",
    "pin 3 papers", "upi se paise gaye", "ifsc kya hota hai", "my father has chest pain", "मेरे पिता को सीने में दर्द है", "😀", "",
]


def test_there_are_enough_cases():
    assert len(HIDDEN) + len(KEPT) >= 150
    assert len(KEPT) >= 60


@pytest.mark.parametrize("message, expected", HIDDEN, ids=lambda value: ascii(value)[:50])
def test_hidden(message, expected):
    if expected.startswith("(") and message.startswith("("):
        assert mask(message).lstrip("(").rstrip(")") == "[PHONE]"
    else:
        assert mask(message) == expected
    assert mask(mask(message)) == mask(message)


@pytest.mark.parametrize("message", KEPT, ids=lambda value: ascii(value)[:50])
def test_kept(message):
    assert mask(message) == message


def test_the_limits_are_written_down():
    assert "names" in privacy.__doc__ and "addresses" in privacy.__doc__
    # Not caught, on purpose: the documentation says so.
    assert mask("My name is Asha, house 12, Shanti Nagar") == "My name is Asha, house 12, Shanti Nagar"


@pytest.mark.parametrize("piece", ["9", "9 ", "nine ", "a@", "a.", "hr 26 ", "otp ", "नौ ", "1,", "ab ", "do ", "dot ", "9.", "at "])
def test_long_text_is_not_slow(piece):
    message = (piece * 2000)[:2000]
    start = time.perf_counter()
    mask(message)
    assert time.perf_counter() - start < 1.0


def test_text_around_a_number_is_unchanged():
    message = "मेरा  नंबर\t9876543210\u200d है — ठीक?"
    assert mask(message).replace("\u200d", "") == "मेरा  नंबर\t[PHONE] है — ठीक?"


@pytest.mark.parametrize("sign", ["\x01", "\u200b", "\u200d", "\u00ad", "\u202e", "\ue000", "\u0378", "\ud800", "\U000e0031"], ids=ascii)
@pytest.mark.parametrize("secret", ["9876501234", "someone@example.com"])
def test_an_invisible_character_cannot_hide_a_number_from_the_mask(sign, secret):
    # They are removed before the message goes to the AI. Then the number would be whole again.
    for hidden in (sign.join(secret), secret[:4] + sign + secret[4:]):
        found = mask(f"call {hidden} now")
        assert secret not in "".join(c for c in found if c != sign) and found.startswith("call ") and found.endswith(" now")
