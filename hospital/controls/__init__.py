import random
from odoo import http
from odoo.http import request
from datetime import date, datetime
from odoo import http
from odoo.http import request
from datetime import date
from collections import defaultdict
from collections import defaultdict, Counter
import random
class CustomController(http.Controller):
    @http.route('/hospital_list', type='http', auth='public', website=True)
    def list_records(self):
        # تحديد الحقول التي نحتاجها فقط
        fields_to_fetch = [
            'patient_date_of_birth',  # العلاقة مع المريض
            'patient_gender_id',  # العلاقة مع المريض
            'patient_nationality_id',  # العلاقة مع المريض
            'treatment_department_id',  # القسم العلاجي
            'marital_status_id',  # الحالة الاجتماعية
            'admissions_id',  # معرف الإدخال
            'discharge_status',  # حالة التفريغ
            'admission_method',  # طريقة الإدخال
            'admission_date',  # تاريخ الإدخال
            'discharge_date',  # تاريخ التفريغ
            'diagnoses_id',  # علاقة One2many مع التشخيصات
            'address_code',
        ]

        # جلب السجلات مع الحقول المحددة فقط
        admissions = request.env['admissions.details'].with_context(active_test=False).search_read(
            [],  # لا شروط هنا (يمكنك إضافة شروط إذا لزم الأمر)
            fields_to_fetch
        )

        # تحضير البيانات مع العلاقات
        records = []
        #دالة لحساب العمر 
        def calculate_age(born):
            today = date.today()
            return today.year - born.year - ((today.month, today.day) < (born.month, born.day))
        # دالة تقوم بحويل الاعمار الى فئات عمرية
        def _calculate_age(date_of_birth):
            if date_of_birth:
                age = calculate_age(date_of_birth)
                if age is None:
                    return 'Unknown'
                elif age < 5:
                    return '0-5'
                else:
                    return f"{(age // 5) * 5}-{((age // 5) + 1) * 5 - 1}"
            else:
                return " "
        
        # لوب لفحص السجلات سجل سجل 
        for admission in admissions:
            treatment_department = admission['treatment_department_id'][1] if admission['treatment_department_id'] else ' '
            marital_status = admission['marital_status_id'][1] if admission['marital_status_id'] else ' '
            nationality = admission['patient_nationality_id'][1] if admission['patient_nationality_id'] else ' '
            # هنا فحص التشخيصات لوحدها بسبب العلاقات بين الجداول
            diagnoses = ""
            if admission['diagnoses_id']:  # إذا كانت هناك تشخيصات موجودة
                diagnosis_records = request.env['diagnoses.rel'].browse(admission['diagnoses_id'])
                for record in diagnosis_records:
                    if record.diagnoses_type_id.name == "نهائي": #جلب التشخيصات النهائية فقط
                        for d in record.diagnoses_id:
                            if d.name:
                                diagnoses = diagnoses + d.name
                                if len(record.diagnoses_id)>1:
                                    diagnoses = diagnoses + '-'
            admission_date=admission['admission_date']
            admission_date=str(admission_date.year)+'/'+str(admission_date.month)
            # إنشاء السجل النهائي مع الحقول المستخدمة فقط
            records.append({
                'id': admission['id'],
                'patient_gender': admission['patient_gender_id'],
                'age': _calculate_age(admission['patient_date_of_birth']),
                'patient_nationality_id': nationality,
                'treatment_department_id': treatment_department,
                'marital_status_id': marital_status,
                'admissions_id': admission['admissions_id'],
                'discharge_status': admission['discharge_status'],
                'admission_method': admission['admission_method'],
                'admission_date': admission_date,  # تحويل التاريخ
                'discharge_date': admission['discharge_date'],  # تحويل التاريخ
                'address_code': admission['address_code'],  # إخفاء الرمز البريدي
                'diagnoses': diagnoses,  # إضافة قائمة التشخيصات
            })

        # تطبيق إخفاء الهوية على البيانات
        records=self.anonymize_data(records)

        # إرسال البيانات المجهولة إلى القالب
        return request.render('hospital.custom_model_template', {'records': records})



    def anonymize_data(self, records):
        quasi_identifiers = ['age', 'patient_gender', 'patient_nationality_id']
        sensitive_field = 'diagnoses'
        # جمع جميع التشخيصات
        all_diagnoses = [record[sensitive_field] for record in records if record[sensitive_field] != '*****']

        # حساب التشخيصات لكل فئة عمرية
        age_group_diagnoses = defaultdict(list)
        for record in records:
            age = record['age']
            diag = record.get(sensitive_field)
            if diag and diag != '*****':
                age_group_diagnoses[age].append(diag)



        # القيم الأكثر شيوعاً لكل حقل غير شبه معرف
        field_values_counter = defaultdict(Counter)
        for record in records:
            for field, value in record.items():
                if field not in quasi_identifiers and field != sensitive_field and not isinstance(value, dict):
                    field_values_counter[field][value] += 1

        # تقسيم السجلات إلى مجموعات
        groups = defaultdict(list)
        for record in records:
            key = tuple(record[field] for field in quasi_identifiers)
            groups[key].append(record)

        anonymized_records = []
        k = 3
        l = 2

        for key, group in groups.items():
            current_group_size = len(group)+1
            
            # تحقيق k-anonymity بإضافة سجلات وهمية إذا لزم الأمر
            if current_group_size < k:
                missing_records = k - current_group_size

                for _ in range(missing_records):
                    dummy_record = {}
                    # نسخ شبه المعرفات من المجموعة الحالية
                    for i, field in enumerate(quasi_identifiers):
                        dummy_record[field] = key[i]

                    # باقي الحقول تؤخذ عشوائيًا من القيم الشائعة على مستوى النظام
                    for field in records[0].keys():
                        if field in quasi_identifiers or field == sensitive_field:
                            continue

                        # الحصول على قائمة بالقيم الممكنة لتلك الحقل
                        possible_values = list(field_values_counter[field].keys())
                        if possible_values:
                            dummy_record[field] = random.choice(possible_values)
                        else:
                            dummy_record[field] = ''

                    # اختيار التشخيص بناءً على الفئة العمرية (عشوائي لكن من الشائعة)
                    age = dummy_record['age']
                    diag_candidates = age_group_diagnoses.get(age, [])
                    
                    if not diag_candidates and all_diagnoses:
                        diag_candidates = all_diagnoses  # fallback: أي تشخيص شائع

                    if diag_candidates:
                        dummy_record[sensitive_field] = random.choice(diag_candidates)
                    else:
                        dummy_record[sensitive_field] = '*****'

                    dummy_record['is_dummy'] = True
                    group.append(dummy_record)

            # التحقق من l-diversity بعد تحقيق k-anonymity
            current_diagnoses = set()
            for record in group:
                diag = record.get(sensitive_field)
                if diag and diag != '*****':
                    current_diagnoses.add(diag)

            if len(current_diagnoses) >= l:
                anonymized_records.extend(group)
                continue

            needed = l - len(current_diagnoses)
            age_group = key[quasi_identifiers.index('age')] if 'age' in quasi_identifiers else None

            available_diagnoses = []
            if age_group and age_group in age_group_diagnoses:
                available_diagnoses = list(set(age_group_diagnoses[age_group]) - current_diagnoses)

            if not available_diagnoses:
                available_diagnoses = [d for d in all_diagnoses if d not in current_diagnoses]

            if not available_diagnoses:
                anonymized_records.extend(group)
                continue

            new_diagnoses = random.choices(available_diagnoses, k=min(needed, len(available_diagnoses)))

            for diagnosis in new_diagnoses:

                dummy_record = {}
                for i, field in enumerate(quasi_identifiers):
                    dummy_record[field] = key[i]

                for field in records[0].keys():
                    if field in quasi_identifiers or field == sensitive_field:
                        continue

                    possible_values = list(field_values_counter[field].keys())
                    if possible_values:
                        dummy_record[field] = random.choice(possible_values)
                    else:
                        dummy_record[field] = ''

                dummy_record[sensitive_field] = diagnosis
                dummy_record['is_dummy'] = True
                group.append(dummy_record)

            anonymized_records.extend(group)
        return anonymized_records
       


class GlobalHospitalController(http.Controller):
    @http.route('/', type='http', auth='public', website=True)
    def global_stats(self):
        admissions = http.request.env['admissions.details'].with_context(active_test=False).search([])
        
        yearly_data = defaultdict(lambda: {
            'total': 0,
            'gender': defaultdict(int),
            'age_groups': defaultdict(int),
            'departments': defaultdict(int),
            'admission_methods': defaultdict(int),
            'discharge_statuses': defaultdict(int),
            'diagnoses': defaultdict(lambda: {'count': 0, 'age_groups': defaultdict(int)}),  # تتبع الفئات العمرية لكل مرض
            'surgeries': defaultdict(int),
            'avg_duration': 0,
            'mortality_rate': 0,
            'cure_rate': 0,
            'avg_age': 0,
            'top_disease': '',  # المرض الأكثر انتشارًا
            'top_disease_age_group': '',  # الفئة العمرية المعرضة
        })
        
        for rec in admissions:
            year = rec.admission_date.year if rec.admission_date else 'غير محدد'
            yearly_data[year]['total'] += 1
            
            # جمع البيانات الأساسية
            yearly_data[year]['gender'][rec.patient_gender_id] += 1
            if rec.patient_date_of_birth:
                age = (datetime.now().date() - rec.patient_date_of_birth).days // 365
                yearly_data[year]['age_groups'][get_age_group(age)] += 1
                yearly_data[year]['avg_age'] += age
            yearly_data[year]['departments'][rec.treatment_department_id.name] += 1
            yearly_data[year]['admission_methods'][rec.admission_method] += 1
            
            # جمع التشخيصات النهائية مع تتبع الفئات العمرية
            for diag_rel in rec.diagnoses_id:
                if diag_rel.diagnoses_type_id.name == 'نهائي':
                    for diag in diag_rel.diagnoses_id:
                        disease = diag.name
                        yearly_data[year]['diagnoses'][disease]['count'] += 1
                        if rec.patient_date_of_birth:
                            age_group = get_age_group(age)
                            yearly_data[year]['diagnoses'][disease]['age_groups'][age_group] += 1
            
            # جمع العمليات
            for surg in rec.pat_surgeries_id:
                yearly_data[year]['surgeries'][surg.surgeries_id.name] += 1
            
            # حالات الخروج
            if rec.discharge_date:
                duration = (rec.discharge_date - rec.admission_date).days
                yearly_data[year]['avg_duration'] += duration
                yearly_data[year]['discharge_statuses'][rec.discharge_status] += 1
        
        # حساب المتوسطات والمعدلات
        for year in yearly_data:
            total = yearly_data[year]['total']
            if total > 0:
                # متوسط العمر
                yearly_data[year]['avg_age'] /= total
                # متوسط مدة الإقامة
                yearly_data[year]['avg_duration'] /= total
                # معدل الوفيات
                deaths = sum(yearly_data[year]['discharge_statuses'].get(status, 0) for status in ['وفاة قبل 48 ساعة', 'وفاة بعد 48 ساعة'])
                yearly_data[year]['mortality_rate'] = (deaths / total) * 100
                # نسبة الشفاء
                cured = yearly_data[year]['discharge_statuses'].get('شفي', 0)
                yearly_data[year]['cure_rate'] = (cured / total) * 100
                # تحديد المرض الأكثر انتشارًا
                if yearly_data[year]['diagnoses']:
                    top_disease = max(
                        yearly_data[year]['diagnoses'].items(),
                        key=lambda x: x[1]['count']
                    )[0]
                    yearly_data[year]['top_disease'] = top_disease
                    # تحديد الفئة العمرية الأكثر تأثرًا بالمرض
                    if yearly_data[year]['diagnoses'][top_disease]['age_groups']:
                        yearly_data[year]['top_disease_age_group'] = max(
                            yearly_data[year]['diagnoses'][top_disease]['age_groups'].items(),
                            key=lambda x: x[1]
                        )[0]
                    else:
                        yearly_data[year]['top_disease_age_group'] = 'غير محدد'
                else:
                    yearly_data[year]['top_disease'] = 'لا يوجد'
                    yearly_data[year]['top_disease_age_group'] = 'غير محدد'
        
        return http.request.render('hospital.global_stats_template', {
            'yearly_data': dict(yearly_data),
        })

def get_age_group(age):
    if age <= 18: return '0-18'
    elif 19 <= age <= 35: return '19-35'
    elif 36 <= age <= 50: return '36-50'
    else: return '51+'


class WebsiteContactController(http.Controller):

    @http.route('/custom-contact', type='http', auth="public", website=True)
    def custom_contact(self, **kwargs):
        return request.render("hospital.custom_contact_page")

    @http.route('/custom-contact/submit', type='http', auth="public", website=True, csrf=True)
    def custom_contact_submit(self, **post):
        print("Data Received in POST: %s", post)

        name = post.get('name')
        email = post.get('email')
        phone = post.get('phone')
        subject = post.get('subject')
        message = post.get('message')

        if name and email and message:
            request.env['contact.request'].create({
                'name': name,
                'email': email,
                'phone': phone,
                'subject': subject,
                'message': message,
            })

        return request.redirect("/custom-contact/thanks")

    @http.route('/custom-contact/thanks', type='http', auth="public", website=True)
    def custom_contact_thanks(self, **kwargs):
        return request.render("hospital.custom_contact_thanks")