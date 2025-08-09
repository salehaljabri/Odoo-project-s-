from datetime import datetime, timedelta
import os
import glob
from odoo import models, api

class DatabaseBackup(models.Model):
    _name = 'database.backup'
    _description = 'Database Backup'

    @api.model
    def create_backup(self):
        """
        وظيفة لإنشاء نسخة احتياطية للقاعدة وإزالة النسخ القديمة.
        """
        # 1. تحديد مسار حفظ النسخ الاحتياطية
        backup_dir = 'D:/var/backups/odoo/'
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)

        # 2. إنشاء اسم ملف النسخة الاحتياطية
        db_name = self.env.cr.dbname
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        backup_file = f"{backup_dir}{db_name}_{timestamp}.dump"

        # 3. تحديد المسار الكامل لـ pg_dump.exe
        pg_dump_path = r'C:\Program Files\PostgreSQL\16\bin\pg_dump.exe'  # استبدل بالمسار الفعلي لـ pg_dump.exe

        # 4. إنشاء النسخة الاحتياطية باستخدام أمر pg_dump
        try:
            # تأكد من استخدام المسار الصحيح مع الاقتباسات
            command = f'"{pg_dump_path}" -Fc -U {self.env.user.login} -d {db_name} -f "{backup_file}"'
            os.system(command)
            print(f"تم إنشاء النسخة الاحتياطية بنجاح: {backup_file}")
        except Exception as e:
            print(f"خطأ أثناء إنشاء النسخة الاحتياطية: {e}")
            return

        # 5. حذف النسخ القديمة بحيث يتم الاحتفاظ بالنسختين الأخيرتين فقط
        try:
            files = sorted(glob.glob(f"{backup_dir}{db_name}_*.dump"), key=os.path.getmtime)
            if len(files) > 2:
                for old_file in files[:-2]:
                    os.remove(old_file)
                    print(f"تم حذف النسخة القديمة: {old_file}")
        except Exception as e:
            print(f"خطأ أثناء حذف النسخ القديمة: {e}")

        # عرض رسالة تأكيد
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'نجاح!',
                'message': f'تم إنشاء النسخة الاحتياطية بنجاح: {backup_file}',
                'sticky': False,
            }
        }