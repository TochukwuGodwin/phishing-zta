"""Builds the CONSTRUCTED demonstration data set (24 messages). Nothing here is a real phishing email:
all domains are reserved (.example) or are public brand domains used only as text, and no message was ever sent.
The set is designed to exercise every indicator and several hard cases. It is NOT evidence of real-world accuracy."""
import os
from email.message import EmailMessage

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "samples", "demo")

def auth(domain, spf="pass", dkim="pass", dmarc="pass"):
    return f"mx.receiver.example; spf={spf} smtp.mailfrom={domain}; dkim={dkim} header.d={domain}; dmarc={dmarc} header.from={domain}"

def mk(folder, name, frm, subject, text, html=None, to="ana@ourcompany.example", reply_to=None, a=None, age=None, atts=()):
    m = EmailMessage()
    m["From"] = frm; m["To"] = to; m["Subject"] = subject; m["Date"] = "Mon, 02 Nov 2026 09:15:00 +0000"
    if reply_to: m["Reply-To"] = reply_to
    if a: m["Authentication-Results"] = a
    if age is not None: m["X-Domain-Age-Days"] = str(age)
    m.set_content(text)
    if html: m.add_alternative(html, subtype="html")
    for fname, data in atts:
        m.add_attachment(data, maintype="application", subtype="octet-stream", filename=fname)
    d = os.path.join(ROOT, folder); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name + ".eml"), "wb") as f: f.write(bytes(m))

P, L = "phishing", "legitimate"
# ---------------- phishing (12) ----------------
mk(P,"P01",'"Microsoft Account Team" <security-noreply@micr0soft.example>',"Action required: unusual sign-in, mailbox suspended in 24 hours",
   "Dear user, verify your account now or access will be suspended.",
   '<p>Dear user, verify your account now or access will be suspended.</p><a href="https://login.micr0soft.example/verify?id=8391">https://account.microsoft.com/verify</a>',
   a=auth("micr0soft.example","fail","none","fail"), age=6)
mk(P,"P02",'"PayPal Support" <service@mailbox-service.example>',"Your account has been limited",
   "Dear customer, we noticed unusual activity. Log in immediately to restore access.",
   '<p>Dear customer, we noticed unusual activity. Log in immediately to restore access.</p><a href="https://mailbox-service.example/restore">Restore access</a>',
   a=auth("mailbox-service.example"), age=12)
mk(P,"P03",'"ExampleService Billing" <billing@examp1eservice.example>',"Your invoice for October",
   "Hi Ana, your invoice for October is ready. Please sign in to review the payment details.",
   '<p>Hi Ana, your invoice for October is ready. Please <a href="https://examp1eservice.example/invoices/oct">sign in</a> to review the payment details.</p>',
   a=auth("examp1eservice.example"), age=5)
mk(P,"P04",'"Anna Costa (CEO)" <office@ceo-desk.example>',"Quick favour",
   "Are you at your desk? I need you to arrange a wire transfer today and I cannot talk. Send me the bank details confirmation as soon as possible.",
   reply_to="anna.costa.ceo@mailhost.example", a=auth("ceo-desk.example"), age=40)
mk(P,"P05",'"DHL Delivery" <tracking@dhI-parcel.example>',"Parcel on hold",
   "Dear customer, your parcel is on hold. Pay the small fee here: https://bit.ly/3xYz12 within 24 hours.",
   a=auth("dhI-parcel.example","fail","fail","fail"), age=3)
mk(P,"P06",'"Mail Admin" <admin@mailbox-cleanup.example>',"Your mailbox is full",
   "Dear user, your mailbox is full and will expire. Confirm your identity: http://192.0.2.45/login",
   a="mx.receiver.example; spf=none; dkim=none; dmarc=none")
mk(P,"P07",'"Acme Payments" <remit@acme-payments.example>',"Remittance advice",
   "Please find the remittance advice attached. Open the attachment to view the payment.",
   a=auth("acme-payments.example"), age=21, atts=[("remittance_advice.html", b"<html></html>")])
mk(P,"P08",'"Apple ID" <noreply@apple-id.example>',"Verify your Apple ID",
   "Dear user, sign in to verify your account.",
   '<p>Dear user, sign in to verify your account.</p><a href="https://xn--appl-9ra.example/signin">Verify now</a>',
   a=auth("apple-id.example","fail","pass","fail"), age=9)
mk(P,"P09",'"IT Helpdesk" <it@company-it-support.example>',"Multi-factor update required",
   "To keep access to your account, scan the QR code in the attached image and sign in within 2 hours.",
   a=auth("company-it-support.example"), age=18, atts=[("scan-to-verify-qr.png", b"\x89PNG")])
mk(P,"P10",'"UEFA Compliance" <compliance@uefa-reports.example>',"Financial compliance report 2026",
   "Please download the financial compliance report for your review.",
   '<p>Please download the financial compliance report for your review.</p><a href="https://uefa-reports.example/download/report2026">Download financial compliance report</a>',
   a=auth("uefa-reports.example"), age=14)
mk(P,"P11",'"DocuSign" <dse@docu-sign-secure.example>',"Document ready for your signature",
   "Hello Ana, a document from Finance is waiting for your signature.",
   '<p>Hello Ana, a document from Finance is waiting for your signature.</p><a href="https://docu-sign-secure.example/s/84771">www.docusign.net/review</a>',
   a=auth("docu-sign-secure.example"), age=11)
mk(P,"P12",'"Rui Matos" <rui.matos@ourcompany.example>',"Updated holiday schedule",
   "Hi Ana, please review the updated holiday schedule. You will need to sign in to view it.",
   '<p>Hi Ana, please review the updated holiday schedule. You will need to <a href="https://sharepoint-docs.example/h/2026">sign in</a> to view it.</p>',
   a=auth("ourcompany.example"), age=3)
# ---------------- legitimate (12) ----------------
mk(L,"L01",'"ExampleService" <no-reply@accounts.exampleservice.example>',"Your password reset code",
   "Hi Ana, you asked to reset your password. Use the link within 30 minutes. If this was not you, ignore this email.",
   '<p>Hi Ana, you asked to reset your password. Use the link within 30 minutes.</p><a href="https://accounts.exampleservice.example/reset?t=abc">Reset password</a>',
   a=auth("exampleservice.example"), age=3650)
mk(L,"L02",'"ExampleService News" <news@mail.exampleservice.example>',"Our November newsletter",
   "Dear customer, here is what is new this month.",
   '<p>Dear customer, here is what is new this month.</p><a href="https://click.mailer-track.example/u/123">Read more</a> <a href="https://bit.ly/3newsltr">Short link</a>',
   a=auth("exampleservice.example"), age=3650)
mk(L,"L03",'"Rui Matos" <rui.matos@ourcompany.example>',"Team meeting on Thursday",
   "Hi Ana, the team meeting is on Thursday at 10:00 in room 2. See you there.", a=auth("ourcompany.example"), age=3650)
mk(L,"L04",'"Acme Supplies" <billing@acme-supplies.example>',"Invoice 20311",
   "Hello, please find invoice 20311 attached. Payment is due at the end of the month.",
   a=auth("acme-supplies.example"), age=2900, atts=[("invoice_20311.pdf", b"%PDF-1.4")])
mk(L,"L05",'"Example Bank" <statements@examplebank.example>',"Your statement is ready",
   "Dear Ana, your October statement is ready. Sign in to your online banking to view it.",
   '<p>Dear Ana, your October statement is ready. <a href="https://www.examplebank.example/login">Sign in to view</a>.</p>',
   a=auth("examplebank.example"), age=5000)
mk(L,"L06",'"Course List" <course-list@lists.university.example>',"[Course] Reminder: exam room changes",
   "Forwarded from the course list: room changes for the exam are listed on the course page.",
   a=auth("lists.university.example","pass","fail","fail"), age=6000)
mk(L,"L07",'"Parcel Carrier" <notify@carrier.example>',"Your parcel is on its way",
   "Hello Ana, your parcel is on its way. Track it here.",
   '<p>Hello Ana, your parcel is on its way.</p><a href="https://carrier-track.example/t/5521">Track it</a>',
   a=auth("carrier.example"), age=2500)
mk(L,"L08",'"HR Team" <hr@ourcompany.example>',"Benefits enrolment now open",
   "Dear colleagues, benefits enrolment is open until the end of the month. Details are on the intranet.",
   '<p>Dear colleagues, benefits enrolment is open until the end of the month.</p><a href="https://intranet.ourcompany.example/benefits">Intranet</a>',
   a=auth("ourcompany.example"), age=3650)
mk(L,"L09",'"ExampleService Security" <security@exampleservice.example>',"New sign-in to your account",
   "Hi Ana, we noticed a new sign-in. If this was not you, reset your password immediately.",
   '<p>Hi Ana, we noticed a new sign-in. If this was not you, <a href="https://accounts.exampleservice.example/security">reset your password</a> immediately.</p>',
   a=auth("exampleservice.example"), age=3650)
mk(L,"L10",'"Rui Matos" <rui.matos@ourcompany.example>',"Please review before 5pm",
   "Urgent: please review the slides before 5pm. https://bit.ly/3slides", a=auth("ourcompany.example"), age=3650)
mk(L,"L11",'"Conference 2026" <info@conference2026.example>',"Registration confirmed",
   "Dear participant, your registration is confirmed. Programme and venue details are below.",
   '<p>Dear participant, your registration is confirmed.</p><a href="https://mail.conference-events.example/c/77">Programme</a>',
   a=auth("conference2026.example"), age=900)
mk(L,"L12",'"Microsoft account team" <account-security-noreply@accountprotection.microsoft.com>',"Microsoft account security info",
   "Hi Ana, a new security info was added to your account. If this was not you, sign in and review your activity.",
   '<p>Hi Ana, a new security info was added to your account.</p><a href="https://account.microsoft.com/activity">Review activity</a>',
   a=auth("microsoft.com"), age=9000)
print("demo set written to", os.path.abspath(ROOT))
