# routes/reset_routes.py
# Password Reset using Python built-in smtplib — Gmail with App Password
#
# In config.py set:
#   MAIL_USERNAME = 'your_gmail@gmail.com'
#   MAIL_PASSWORD = 'xxxx xxxx xxxx xxxx'   (16-digit App Password)

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from flask import (Blueprint, render_template, request,
                   redirect, url_for, flash, current_app)

from models.admin_model import (
    get_user_by_email_for_reset, create_reset_token,
    get_valid_token, mark_token_used, update_user_password
)
from utils.password_utils import hash_password
from utils.validators import is_valid_password

reset_bp = Blueprint('reset', __name__)


# ── SMTP server auto-detection ────────────────────────────────
def _get_smtp_settings(email_address):
    domain = email_address.strip().split('@')[-1].lower()
    smtp_map = {
        'gmail.com':     ('smtp.gmail.com',            587),
        'outlook.com':   ('smtp-mail.outlook.com',     587),
        'hotmail.com':   ('smtp-mail.outlook.com',     587),
        'live.com':      ('smtp-mail.outlook.com',     587),
        'yahoo.com':     ('smtp.mail.yahoo.com',       587),
        'yahoo.in':      ('smtp.mail.yahoo.com',       587),
        'yahoo.co.in':   ('smtp.mail.yahoo.com',       587),
        'zoho.com':      ('smtp.zoho.com',             587),
        'icloud.com':    ('smtp.mail.me.com',          587),
    }
    return smtp_map.get(domain, (f'smtp.{domain}', 587))


# ── Email builder & sender ────────────────────────────────────
def _send_reset_email(user, reset_url):
    cfg           = current_app.config
    mail_username = (cfg.get('MAIL_USERNAME') or '').strip()
    # Remove spaces from App Password (Google sometimes shows with spaces)
    mail_password = (cfg.get('MAIL_PASSWORD') or '').replace(' ', '').strip()

    if not mail_username or not mail_password:
        raise ValueError(
            "MAIL_USERNAME or MAIL_PASSWORD is empty in config.py"
        )

    smtp_server, smtp_port = _get_smtp_settings(mail_username)

    # Build plain text body
    plain = (
        f"Hi {user['full_name']},\n\n"
        f"Reset your PortfolioGen password here:\n\n"
        f"{reset_url}\n\n"
        f"This link expires in 30 minutes.\n\n"
        f"If you did not request this, ignore this email.\n\n"
        f"- PortfolioGen"
    )

    # Build HTML body
    html = f"""<!DOCTYPE html>
<html>
<body style="margin:0;padding:0;background:#f3f4f6;font-family:Arial,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0">
  <tr>
    <td align="center" style="padding:40px 16px;">
      <table width="520" cellpadding="0" cellspacing="0"
             style="background:#fff;border-radius:8px;border:1px solid #e5e7eb;">
        <tr>
          <td style="background:#0d6efd;padding:24px 32px;border-radius:8px 8px 0 0;">
            <h1 style="margin:0;color:#fff;font-size:20px;">PortfolioGen</h1>
          </td>
        </tr>
        <tr>
          <td style="padding:32px;">
            <h2 style="margin:0 0 16px;color:#111827;font-size:20px;">Reset Your Password</h2>
            <p style="margin:0 0 8px;color:#374151;font-size:15px;">
              Hi <strong>{user['full_name']}</strong>,
            </p>
            <p style="margin:0 0 28px;color:#6b7280;font-size:15px;line-height:1.6;">
              We received a password reset request for your account.
              Click the button below to set a new password.
            </p>
            <a href="{reset_url}"
               style="display:inline-block;background:#0d6efd;color:#fff;
                      padding:14px 32px;border-radius:6px;font-size:15px;
                      font-weight:600;text-decoration:none;">
              Reset My Password
            </a>
            <p style="margin:28px 0 0;color:#9ca3af;font-size:12px;line-height:1.8;">
              Or copy this link:<br>
              <a href="{reset_url}" style="color:#0d6efd;word-break:break-all;">{reset_url}</a>
            </p>
            <p style="margin:16px 0 0;color:#9ca3af;font-size:12px;">
              This link expires in <strong>30 minutes</strong>.
              If you did not request this, ignore this email.
            </p>
          </td>
        </tr>
        <tr>
          <td style="padding:16px 32px;border-top:1px solid #e5e7eb;background:#f9fafb;
                     border-radius:0 0 8px 8px;">
            <p style="margin:0;color:#d1d5db;font-size:11px;">
              &copy; 2024 PortfolioGen — Student Portfolio Generator
            </p>
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>
</body>
</html>"""

    # Build MIME message
    msg            = MIMEMultipart('alternative')
    msg['Subject'] = 'Reset Your PortfolioGen Password'
    msg['From']    = f'PortfolioGen <{mail_username}>'
    msg['To']      = user['email']
    msg.attach(MIMEText(plain, 'plain'))
    msg.attach(MIMEText(html,  'html'))

    # Send via STARTTLS
    context = ssl.create_default_context()
    with smtplib.SMTP(smtp_server, smtp_port, timeout=20) as server:
        server.set_debuglevel(0)   # set to 1 to see SMTP conversation in terminal
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(mail_username, mail_password)
        server.sendmail(
            from_addr=mail_username,
            to_addrs=[user['email']],
            msg=msg.as_string()
        )

    current_app.logger.info(
        f"Reset email sent to {user['email']} via {smtp_server}"
    )


# ── Step 1: Forgot password ───────────────────────────────────
@reset_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()

        if not email:
            flash('Please enter your email address.', 'danger')
            return render_template('forgot_password.html')

        user = get_user_by_email_for_reset(email)

        if not user:
            # Don't reveal whether email exists — show generic message
            flash(
                'If that email is registered, a reset link has been sent. '
                'Check your inbox and spam folder.',
                'info'
            )
            return redirect(url_for('auth.login'))

        # User exists — try to send email
        try:
            token     = create_reset_token(user['id'])
            reset_url = url_for('reset.reset_password',
                                token=token, _external=True)
            _send_reset_email(user, reset_url)
            flash(
                'Password reset link sent! Check your inbox and spam folder.',
                'success'
            )

        except smtplib.SMTPAuthenticationError:
            flash(
                'Email authentication failed. '
                'Check MAIL_USERNAME and MAIL_PASSWORD in config.py. '
                'For Gmail, make sure you are using the 16-digit App Password '
                '(not your regular Gmail password).',
                'danger'
            )
            return render_template('forgot_password.html', email=email)

        except smtplib.SMTPConnectError:
            flash(
                'Could not connect to email server. '
                'Check your internet connection and try again.',
                'danger'
            )
            return render_template('forgot_password.html', email=email)

        except smtplib.SMTPException as e:
            flash(f'Email error: {str(e)}. Please try again.', 'danger')
            return render_template('forgot_password.html', email=email)

        except ValueError as e:
            flash(
                f'Email not configured: {str(e)}',
                'danger'
            )
            return render_template('forgot_password.html', email=email)

        except Exception as e:
            current_app.logger.error(f"Unexpected email error: {e}")
            flash(
                f'Could not send email ({type(e).__name__}: {e}). '
                'Check config.py settings.',
                'danger'
            )
            return render_template('forgot_password.html', email=email)

        return redirect(url_for('auth.login'))

    return render_template('forgot_password.html')


# ── Step 2: Reset password ────────────────────────────────────
@reset_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    row = get_valid_token(token)
    if not row:
        flash(
            'This reset link is invalid or has expired. '
            'Please request a new one.',
            'danger'
        )
        return redirect(url_for('reset.forgot_password'))

    if request.method == 'POST':
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        if not is_valid_password(password):
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('reset_password.html', token=token)

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('reset_password.html', token=token)

        update_user_password(row['user_id'], hash_password(password))
        mark_token_used(token)
        flash('Password updated successfully! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('reset_password.html', token=token)