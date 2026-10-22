from email.mime.image import MIMEImage
from html import escape
from pathlib import Path

from django.conf import settings
from django.core.mail import EmailMultiAlternatives

from accounts.models import User


def send_password_reset_email(user: User, reset_url: str) -> None:
    timeout_minutes = settings.PASSWORD_RESET_TIMEOUT // 60
    subject = "Promjena lozinke za AI asistenta Marka"
    text = (
        f"Pozdrav {user.first_name},\n\n"
        "Poslali ste zahtjev za promjenu lozinke naloga.\n\n"
        f"Postavite novu lozinku putem sljedećeg linka:\n{reset_url}\n\n"
        f"Link važi {timeout_minutes} minuta.\n\n"
        "Ako niste poslali ovaj zahtjev, zanemarite ovu poruku.\n\n"
        "Marko\n"
        "AI asistent"
    )
    html = f"""
        <div style="color:#1a1c1b;font-family:Arial,sans-serif;font-size:14px;line-height:1.6">
          <p>Pozdrav {escape(user.first_name)},</p>
          <p>Poslali ste zahtjev za promjenu lozinke naloga.</p>
          <p>
            <a href="{escape(reset_url)}"
               style="display:inline-block;border-radius:8px;background:#27251e;color:#ffffff;
                      padding:10px 18px;text-decoration:none;font-weight:600">
              Postavite novu lozinku
            </a>
          </p>
          <p style="color:#635e54">Link važi {timeout_minutes} minuta.</p>
          <p>Ako niste poslali ovaj zahtjev, zanemarite ovu poruku.</p>
          <table role="presentation" cellspacing="0" cellpadding="0"
                 style="margin-top:28px;border-top:1px solid #e9e2d5;padding-top:16px">
            <tr>
              <td style="padding-right:12px;vertical-align:middle">
                <img src="cid:marko-logo" alt="" width="52"
                     style="display:block;width:52px;height:auto;border:0">
              </td>
              <td style="vertical-align:middle">
                <div style="color:#12100a;font-size:17px;font-weight:600;line-height:1.3">
                  Marko
                </div>
                <div style="color:#635e54;font-size:12px;line-height:1.4">AI asistent</div>
              </td>
            </tr>
          </table>
        </div>
    """
    email = EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[user.email],
    )
    email.attach_alternative(html, "text/html")
    logo = MIMEImage(
        (Path(__file__).parent / "email_assets" / "marko-logo.png").read_bytes(),
        _subtype="png",
    )
    logo.add_header("Content-ID", "<marko-logo>")
    logo.add_header("Content-Disposition", "inline", filename="marko-logo.png")
    email.mixed_subtype = "related"
    email.attach(logo)
    email.send()
