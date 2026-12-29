import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_otp_email(to_email: str, otp: str) -> None:
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    smtp_port = int(os.getenv("SMTP_PORT", "465").strip())
    smtp_user = (os.getenv("SMTP_USER") or "").strip()
    smtp_password = (os.getenv("SMTP_PASSWORD") or "").replace(" ", "").strip()

    if not smtp_user or not smtp_password:
        print(f"[DEBUG OTP - CHƯA CẤU HÌNH SMTP] Email: {to_email} | OTP: {otp}")
        return

    msg = EmailMessage()
    msg["Subject"] = "Mã xác nhận đặt lại mật khẩu"
    msg["From"] = smtp_user
    msg["To"] = to_email
    msg.set_content(
        f"Mã OTP để đặt lại mật khẩu của bạn là: {otp}\n"
        f"Mã này có hiệu lực trong vòng 10 phút.\n"
        f"Nếu bạn không yêu cầu đổi mật khẩu, hãy bỏ qua email này."
    )

    if smtp_port == 465:
        with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)