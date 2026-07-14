from celery_app import celery_app
from models.models import db, Booking, Trek, User
from app import app
import csv
import os
import time
from datetime import datetime, timedelta
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email(to_email, subject, body, is_html=False):
    """
    Sends an email using smtp.gmail.com with SSL/TLS.
    """
    sender_email = "admin.trek.mad2@gmail.com"
    sender_password = "peag zxce itml ukfw"
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    msg['From'] = f"TMA Admin <{sender_email}>"
    msg['To'] = to_email
    
    if is_html:
        part = MIMEText(body, 'html')
    else:
        part = MIMEText(body, 'plain')
    msg.attach(part)
    
    try:
        server = smtplib.SMTP(smtp_server, smtp_port, timeout=10)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, msg.as_string())
        server.quit()
        print(f"[EMAIL SUCCESS] Sent to {to_email}")
        return True
    except Exception as e:
        print(f"[EMAIL ERROR] Failed to send to {to_email}: {e}")
        return False

@celery_app.task
def send_email_task(to_email, subject, body, is_html=False):
    send_email(to_email, subject, body, is_html)

@celery_app.task(bind=True)
def export_history_csv_task(self, user_id, task_id, exports_dir):
    """
    Asynchronously export a user's booking history to CSV.
    """
    time.sleep(3) # Simulate a longer batch process
    
    with app.app_context():
        try:
            bookings = Booking.query.filter_by(user_id=user_id).all()
            filename = f"{task_id}.csv"
            filepath = os.path.join(exports_dir, filename)
            
            with open(filepath, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Booking ID', 'User ID', 'Trek Name', 'Location', 'Booking Status', 'Booking Date', 'Start Date', 'End Date'])
                for b in bookings:
                    writer.writerow([
                        b.booking_id,
                        b.user_id,
                        b.trek.trek_name,
                        b.trek.trek_location,
                        b.booking_status,
                        b.booking_date.strftime('%Y-%m-%d %H:%M:%S'),
                        b.trek.start_date.strftime('%Y-%m-%d'),
                        b.trek.end_date.strftime('%Y-%m-%d')
                    ])
            
            # Return static download path relative to frontend URL
            return {
                "status": "SUCCESS",
                "download_url": f"/api/static/exports/{filename}"
            }
        except Exception as e:
            raise self.retry(exc=e, countdown=5, max_retries=1)


@celery_app.task
def send_daily_reminders_task():
    """
    Asynchronously process and send daily reminders to users who have treks starting in the next 3 days.
    """
    with app.app_context():
        today = datetime.now().date()
        target_date = today + timedelta(days=3)
        
        treks = Trek.query.filter(Trek.start_date >= today, Trek.start_date <= target_date).all()
        reminders_sent = []
        
        for t in treks:
            bookings = Booking.query.filter_by(trek_id=t.trek_id, booking_status='Booked').all()
            for b in bookings:
                reminder_msg = f"Reminder to {b.user.username}: Your trek '{t.trek_name}' is starting on {t.start_date.strftime('%Y-%m-%d')} at {t.trek_location}! Instructions: Please bring hiking shoes and rain jacket."
                print(f"[CELERY DAILY REMINDER LOG] {reminder_msg}")
                # Trigger real email send
                send_email_task.delay(b.user.email, f"Upcoming Trek Reminder - {t.trek_name}", reminder_msg)
                reminders_sent.append({
                    "username": b.user.username,
                    "email": b.user.email,
                    "trek_name": t.trek_name,
                    "start_date": t.start_date.strftime('%Y-%m-%d'),
                    "message": reminder_msg
                })
        return {
            "message": f"Daily reminder process complete. Sent {len(reminders_sent)} reminders.",
            "reminders": reminders_sent
        }


@celery_app.task
def generate_monthly_report_task(reports_dir=None):
    """
    Asynchronously generate a monthly trekking activity report for Admin using HTML.
    """
    if reports_dir is None:
        reports_dir = os.path.join(app.root_path, 'static', 'reports')
    os.makedirs(reports_dir, exist_ok=True)
    
    with app.app_context():
        total_treks = Trek.query.count()
        total_users_participated = Booking.query.filter_by(booking_status='Completed').count()
        
        treks = Trek.query.all()
        popular_treks_list = []
        for t in treks:
            booking_count = len(t.bookings)
            popular_treks_list.append((t.trek_name, booking_count))
        popular_treks_list = sorted(popular_treks_list, key=lambda x: x[1], reverse=True)[:3]
        
        month_name = datetime.now().strftime('%B_%Y')
        report_filename = f"monthly_report_{month_name}.html"
        report_filepath = os.path.join(reports_dir, report_filename)
        
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Monthly Trekking Activity Report - {month_name}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; color: #333; }}
        h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        .stat-box {{ background: #f8f9fa; border-left: 4px solid #3498db; padding: 15px; margin: 15px 0; border-radius: 4px; }}
        table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #3498db; color: white; }}
        tr:nth-child(even) {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
    <h1>Monthly Trekking Activity Report - {month_name.replace('_', ' ')} (via Celery)</h1>
    <div class="stat-box">
        <h3>Summary Metrics</h3>
        <p><strong>Total Treks Conducted:</strong> {total_treks}</p>
        <p><strong>Total Users Participated (Completed Bookings):</strong> {total_users_participated}</p>
    </div>
    
    <h3>Popular Treks</h3>
    <table>
        <tr>
            <th>Trek Name</th>
            <th>Total Bookings</th>
        </tr>
    """
        for trek_name, count in popular_treks_list:
            html_content += f"""
            <tr>
                <td>{trek_name}</td>
                <td>{count}</td>
            </tr>"""
            
        html_content += """
        </table>
        <p style="margin-top: 40px; font-size: 0.8em; color: #7f8c8d;">This report was generated automatically via Celery on the first day of the month.</p>
</body>
</html>
"""
        
        with open(report_filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        print(f"[CELERY MONTHLY REPORT LOG] Generated report at: {report_filepath}")
        
        # Send monthly report email to Admin
        admin_user = User.query.filter_by(role='admin').first()
        admin_email = admin_user.email if admin_user else "admin@trek.com"
        
        # Send to admin email and copy to the configured Gmail for testing verification
        send_email_task.delay(admin_email, f"Monthly Trekking Activity Report - {month_name.replace('_', ' ')}", html_content, is_html=True)
        if admin_email != "admin.trek.mad2@gmail.com":
            send_email_task.delay("admin.trek.mad2@gmail.com", f"Monthly Trekking Activity Report - {month_name.replace('_', ' ')}", html_content, is_html=True)
            
        return {
            "report_url": f"/api/static/reports/{report_filename}",
            "filename": report_filename
        }
