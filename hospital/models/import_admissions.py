from odoo import models, fields
import base64
from io import BytesIO
from odoo.exceptions import ValidationError
import logging
import pandas as pd

_logger = logging.getLogger(__name__)

class AdmissionsImportWizard(models.TransientModel):
    _name = 'admissions.import.wizard'
    _description = 'Import Admissions from Excel'

    excel_file = fields.Binary(string="Excel File", required=True)
    excel_file_name = fields.Char(string="File Name")

    def import_admissions(self):
        """استيراد بيانات القبول من ملف Excel."""
        if not self.excel_file:
            raise ValidationError("الرجاء تحميل ملف Excel.")

        try:
            # قراءة ملف Excel باستخدام Pandas
            excel_data = base64.b64decode(self.excel_file)
            df = pd.read_excel(BytesIO(excel_data))

            # تعيين رؤوس الأعمدة - تأكد من تطابقها تمامًا مع ملف Excel
            columns_mapping = {
                "رقم الملف": "admissions_id",
                "تاريخ الدخول": "admission_date",
                "تاريخ الخروج": "discharge_date",
                "القسم العلاجي": "treatment_department_id",
                "السرير": "bed_no_id",
                "الغرفة": "room",
                "المريض": "patient_id",
                "تاريخ الميلاد": "patient_date_of_birth",
                "رقم الهاتف": "patient_phone_num",
                "الجنس": "patient_gender_id",
                "الجنسية": "patient_nationality_id",
                "الحالة الاجتماعية": "marital_status_id",
                "الحي": "address_id",
                "المديرية": "address_directorate_id",
                "المحافظة": "address_governorate_id",
                "كود العنوان": "address_code",
                "اسم المرافق": "guardian_id",
                "رقم المرافق": "guardian_phnoe",
                "صلة القرابة": "guardian_relationship",
                "حي المرافق": "guardian_address_id",
                "مديرية المرافق": "guardian_address_directorate_id",
                "محافظة المرافق": "guardian_address_governorate_id",
                "العمليات": "pat_surgeries_id",
                "التشخيص": "diagnoses_id",
                "الدكتور الأمر بالدخول": "admitting_doctor_id",
                "الموظف الأمر بالدخول": "admitting_employee_id",
                "طريقة الدخول": "admission_method",
                "الدكتور الأمر بالخروج": "discharging_doctor_id",
                "الموظف الأمر بالخروج": "discharging_employee_id",
                "حالة الخروج": "discharge_status",
                "التاريخ المرضي": "history",
                "ملاحظات": "discharge_notes",
                "العلاج": "medicating",
            }

            # التكرار عبر الصفوف وإنشاء السجلات
            for index, row in df.iterrows():
                record_data = {}
                for excel_col, odoo_field in columns_mapping.items():
                    if excel_col in row:  # تأكد من وجود العمود في ملف Excel
                        value = row[excel_col]
                        if pd.notna(value):  # تحقق من القيم غير الفارغة
                            if odoo_field in ['treatment_department_id', 'bed_no_id','room', 'patient_id', 'marital_status_id', 'address_id', 'guardian_id', 'admitting_doctor_id', 'admitting_employee_id', 'discharging_doctor_id', 'discharging_employee_id', 'room', 'patient_gender_id', 'patient_nationality_id', 'guardian_relationship', 'guardian_address_id', 'guardian_address_directorate_id', 'guardian_address_governorate_id', 'admission_method', 'discharge_status']:
                                # البحث عن السجلات ذات الصلة باستخدام الاسم (أو القيمة مباشرة لبعض الحقول)
                                related_model_name = self.env['admissions.details']._fields.get(odoo_field).comodel_name
                                if related_model_name:
                                    related_model = self.env[related_model_name]
                                    related_record = related_model.search([('name', '=', value)], limit=1)
                                    if related_record:
                                        record_data[odoo_field] = related_record.id
                                    elif odoo_field in ['treatment_department_id', 'bed_no_id', 'patient_id', 'marital_status_id', 'address_id', 'guardian_id']:
                                        # إنشاء سجل جديد إذا لم يتم العثور عليه لبعض العلاقات الرئيسية
                                        new_record = related_model.create({'name': value})
                                        record_data[odoo_field] = new_record.id
                                    elif odoo_field in ['room', 'patient_gender_id', 'patient_nationality_id', 'guardian_relationship', 'guardian_address_id', 'guardian_address_directorate_id', 'guardian_address_governorate_id', 'admission_method', 'discharge_status']:
                                        # للحقول التي قد تكون قيم اختيارية أو معرفات مباشرة
                                        record_data[odoo_field] = value
                                else:
                                    # للحقول التي لا ترتبط بنموذج آخر بشكل مباشر (مثل Selection أو Char)
                                    record_data[odoo_field] = value
                            elif odoo_field == 'pat_surgeries_id':
                                # معالجة العمليات
                                surgery_names = [s.strip() for s in str(value).split(';') if pd.notna(value)]
                                surgery_ids = []
                                for surgery_name in surgery_names:
                                    surgery = self.env['surgeries'].search([('name', '=', surgery_name)], limit=1)
                                    if surgery:
                                        surgery_ids.append((0, 0, {'surgeries_id': surgery.id}))  # إنشاء سجل في pat.surgeries
                                    else:
                                        new_surgery = self.env['surgeries'].create({'name': surgery_name})
                                        surgery_ids.append((0, 0, {'surgeries_id': new_surgery.id})) # إنشاء سجل في pat.surgeries
                                record_data[odoo_field] = surgery_ids
                            elif odoo_field == 'diagnoses_id':
                                # معالجة التشخيصات
                                diagnoses_data = [d.strip() for d in str(value).split(';') if pd.notna(value)]
                                diagnosis_ids = []
                                for diagnosis_data in diagnoses_data:
                                    try:
                                        diagnosis_type_name, diagnosis_name = diagnosis_data.split(':')
                                        diagnosis_type = self.env['diagnoses.type'].search([('name', '=', diagnosis_type_name.strip())], limit=1)
                                        if not diagnosis_type:
                                            diagnosis_type = self.env['diagnoses.type'].create({'name': diagnosis_type_name.strip()})
                                        diagnosis = self.env['diagnoses'].search([('name', '=', diagnosis_name.strip())], limit=1)
                                        if not diagnosis:
                                            diagnosis = self.env['diagnoses'].create({'name': diagnosis_name.strip()})
                                        diagnosis_ids.append((0, 0, {'diagnoses_type_id': diagnosis_type.id, 'diagnoses_id': [(4, diagnosis.id)]}))
                                    except ValueError:
                                        _logger.warning(f"تنسيق تشخيص غير صالح: {diagnosis_data}")
                                record_data[odoo_field] = diagnosis_ids
                            elif odoo_field in ['patient_phone_num', 'guardian_phnoe', 'admissions_id']:
                                # معالجة أرقام الهواتف و admissions_id
                                try:
                                    record_data[odoo_field] = int(value)
                                except ValueError:
                                    _logger.warning(f"قيمة غير صالحة للتحويل إلى عدد صحيح ({odoo_field}): {value}")
                                    record_data[odoo_field] = 0  # أو قيمة افتراضية أخرى
                            elif odoo_field in ['admission_date', 'discharge_date', 'patient_date_of_birth']:
                                # معالجة التواريخ
                                try:
                                    record_data[odoo_field] = pd.to_datetime(value).strftime('%Y-%m-%d')
                                except ValueError:
                                    _logger.warning(f"تنسيق تاريخ غير صالح ({odoo_field}): {value}")
                            else:
                                # للحقول النصية أو غير المعالجة بشكل خاص
                                record_data[odoo_field] = value
                try:
                    self.env['admissions.details'].create(record_data)
                except Exception as e:
                    _logger.error(f"خطأ في إنشاء سجل القبول: {e} - البيانات: {record_data}")

            # إشعار النجاح
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'نجاح!',
                    'message': 'تم استيراد سجلات القبول بنجاح.',
                    'sticky': False,
                }
            }

        except Exception as e:
            raise ValidationError(f"حدث خطأ أثناء الاستيراد: {str(e)}")