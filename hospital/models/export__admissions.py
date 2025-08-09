import pandas as pd
from odoo import models
from odoo.http import request
class export_admission(models.Model):
    _name = 'export.admission'
    _description = 'export Admissions to Excel'

    def export_to_excel(self, fields=None, *, _is_toplevel_call=True,mode):
            if mode ==1 :
                """
                دالة تقوم بتصدير البيانات إلى Excel وإرجاعها بصيغة صحيحة لـ Odoo.
                """
                form_fields = [
                ("admissions_id", "رقم الملف"),
                ("admission_date", "تاريخ الدخول"),
                ("discharge_date", "تاريخ الخروج"),
                ("treatment_department_id", "القسم العلاجي"),
                ("bed_no_id", "السرير"),
                ("room", "الغرفة"),
                ("patient_id", "المريض"),
                ("patient_date_of_birth", "تاريخ الميلاد"),
                ("patient_phone_num", "رقم الهاتف"),
                ("patient_gender_id", "الجنس"),
                ("patient_nationality_id", "الجنسية"),
                ("marital_status_id", "الحالة الاجتماعية"),
                ("address_id", "الحي"),
                ("address_directorate_id", "المديرية"),
                ("address_governorate_id", "المحافظة"),
                ("address_code", "كود العنوان"),
                ("guardian_id", "اسم المرافق"),
                ("guardian_phnoe", "رقم المرافق"),
                ("guardian_relationship", "صلة القرابة"),
                ("guardian_address_id", "حي المرافق"),
                ("guardian_address_directorate_id", "مديرية المرافق"),
                ("guardian_address_governorate_id", "محافظة المرافق"),
                ("pat_surgeries_id", "العمليات"),  # Many2many
                ("diagnoses_id", "التشخيص"),      # Many2many
                ("admitting_doctor_id", "الدكتور الأمر بالدخول"),
                ("admitting_employee_id", "الموظف الأمر بالدخول"),
                ("admission_method", "طريقة الدخول"),
                ("discharging_doctor_id", "الدكتور الأمر بالخروج"),
                ("discharging_employee_id", "الموظف الأمر بالخروج"),
                ("discharge_status", "حالة الخروج"),
                ("history", "التاريخ المرضي"),
                ("discharge_notes", "ملاحظات"),
                ("medicating", "العلاج"),
            ]
            elif mode ==2:
                """
                دالة تقوم بتصدير البيانات إلى Excel وإرجاعها بصيغة صحيحة لـ Odoo.
                """
                form_fields = [
                ("admission_date", "تاريخ الدخول"),
                ("discharge_date", "تاريخ الخروج"),
                ("treatment_department_id", "القسم العلاجي"),
                ("patient_date_of_birth", "تاريخ الميلاد"),
                ("patient_gender_id", "الجنس"),
                ("patient_nationality_id", "الجنسية"),
                ("marital_status_id", "الحالة الاجتماعية"),
                ("address_code", "كود العنوان"),
                ("pat_surgeries_id", "العمليات"),  # Many2many
                ("diagnoses_id", "التشخيص"),      # Many2many
                ("admission_method", "طريقة الدخول"),
                ("discharge_status", "حالة الخروج"),
                ("history", "التاريخ المرضي"),
                ("discharge_notes", "ملاحظات"),
                ("medicating", "العلاج"),
            ]
            # البحث عن جميع السجلات
            all_records = request.env['admissions.details'].with_context(active_test=False).search([])
            print(all_records)
            if not all_records:
                return [], []  # إرجاع قائمة فارغة بدلاً من Response

            # تحضير البيانات للملف
            columns_headers = [field[1] for field in form_fields]
            export_data = []

            for record in all_records:
                row_data = []
                for field_name, _ in form_fields:
                    field_value = ""

                    try:
                        if field_name in record._fields:
                            field = record._fields[field_name]
                            value = record[field_name]

                            # معالجة العلاقات Many2one
                            if field.type == 'many2one' and value:

                                field_value = value.display_name or ""

                            # معالجة العلاقات Many2many و One2many
                            elif field.type == 'one2many' and value:
                                if field_name == "pat_surgeries_id":
                                    # استخراج العمليات المرتبطة
                                    surgeries = value.mapped('surgeries_id')
                                    surgeries_names = [surgery.name for surgery in surgeries]
                                    field_value = "; ".join(surgeries_names)
                                elif field_name == "diagnoses_id":
                                    # استخراج التشخيصات المرتبطة
                                    diagnoses = value
                                    print(len(diagnoses.diagnoses_type_id))
                                    if len(diagnoses.diagnoses_type_id)==1:
                                        for diagnosis in diagnoses:
                                            print(diagnosis.diagnoses_type_id.name)
                                            if len(diagnosis.diagnoses_id) > 1:
                                                diagnoses_names=""
                                                for split_diagnosis  in diagnosis.diagnoses_id:
                                                    diagnoses_names=diagnoses_names+'-'+split_diagnosis.name
                                            else:
                                                for diagnosi in diagnosis.diagnoses_id:
                                                    diagnoses_names = diagnosi.name
                                        field_value =diagnosis.diagnoses_type_id.name+':'+diagnoses_names
                                    else:
                                        diagnoses_names=""
                                        for diagnosis in diagnoses:
                                            print(diagnosis.diagnoses_type_id.name)
                                            if len(diagnosis.diagnoses_id) > 1:
                                                diagnoses_names=diagnoses_names+diagnosis.diagnoses_type_id.name+":"
                                                for split_diagnosis  in diagnosis.diagnoses_id:
                                                    diagnoses_names=diagnoses_names+'-'+split_diagnosis.name
                                                diagnoses_names=diagnoses_names+';'
                                                
                                            else:
                                                diagnoses_names=diagnoses_names+diagnosis.diagnoses_type_id.name+":"
                                                for diagnosi in diagnosis.diagnoses_id:
                                                    diagnoses_names = diagnoses_names+diagnosi.name
                                                diagnoses_names=diagnoses_names+';'
                                        field_value =diagnoses_names

                            # معالجة الحقول ذات العلاقة related
                            elif field.related:
                                related_value = record
                                for rel in field.related.split('.'):
                                    related_value = getattr(related_value, rel, None) if related_value else None
                                field_value = str(related_value) if related_value else ""

                            # تحويل جميع القيم إلى نصوص
                            else:
                                field_value = str(value) if value else ""

                    except Exception as e:
                        field_value = f"خطأ: {str(e)}"  # في حالة وجود خطأ أثناء القراءة

                    row_data.append(field_value)  # إضافة القيمة إلى الصف الحالي
                export_data.append(row_data)  # إضافة الصف الحالي إلى البيانات الرئيسية

            # تحويل البيانات إلى DataFrame
            df = pd.DataFrame(export_data, columns=columns_headers)
            # تصدير DataFrame إلى ملف Excel
            file_path="d:\\output.xlsx"
            df.to_excel(file_path, index=False)

            self.env['bus.bus']._sendone(
            self.env.user.partner_id,
            'simple_notification',
            {
                'title': 'نجاح!',
                'message': f'({file_path}) تم تصدير الملف الى ',
                'type':'success',
                'sticky': False,
            }
            )