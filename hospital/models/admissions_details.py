from datetime import timedelta
from odoo import models, fields ,api
from odoo.exceptions import ValidationError
from odoo.http import request 

class AdmissionsDetails(models.Model):
    _name = 'admissions.details'
    _description = 'Admissions Details'
    _rec_name= 'admissions_id'
    active =fields.Boolean(default=True)
    create_date = fields.Datetime(string="Creation Date", readonly=True)

    # يمكن الاعتماد على الحقل id الافتراضي في أودو، ولكن إذا أردت تخزين قيمة AdmissionsID:
    admissions_id = fields.Integer(string='Admissions ID',required=True)
    admission_date = fields.Date(string='Admission Date',required=True)
    discharge_date = fields.Date(string='Discharge Date',required=True)
    discharge_notes = fields.Text(string='Discharge Notes')
    medicating = fields.Text(string='Medicating')
    history = fields.Text(string='History')
    
    #  __________START________علاقات الموظفين و ادخال اوظائف بشكل مباشر بمجرد ادخال الاسم في الخانة في العرض__________
    admitting_doctor_id = fields.Many2one('employees', string='Admitting Doctor', domain=[('jobid.name', '=', 'دكتور')])
    admitting_employee_id = fields.Many2one('employees', string='Admitting Employee', domain=[('jobid.name', '=', 'موظف')])
    discharging_doctor_id = fields.Many2one('employees', string='Discharging Doctor', domain=[('jobid.name', '=', 'دكتور')])
    discharging_employee_id = fields.Many2one('employees', string='Discharging Employee', domain=[('jobid.name', '=', 'موظف')])

    @api.model
    def create(self, vals):
        record = super(AdmissionsDetails, self).create(vals)
        # تحديث وظيفة الموظف عند الانشاء دون الحاجه لادخال الوظيفة
        self._update_employee_job(record)
        # تسجيل نشاط الإنشاء
        record._log_activity('create', f"تم إنشاء السجل {record.admissions_id}")
        return record

    def write(self, vals):
        result = super(AdmissionsDetails, self).write(vals)
        for record in self:
            self._update_employee_job(record)
            # تسجيل نشاط التعديل قبل التحديث
            record._log_activity('write', f"تم تعديل السجل {record.admissions_id}")
        return result

    def unlink(self):
        # تسجيل نشاط الحذف قبل الحذف
        for record in self:
            record._log_activity('unlink', f"تم حذف السجل {record.admissions_id}")
        return super(AdmissionsDetails, self).unlink()

    def _log_activity(self, action, details=''):
        """
        تسجيل النشاط في سجل الأنشطة.
        """
        self.env['user.activity.log'].create({
            'user_id': self.env.user.id,
            'action': action,
            'record_id': self.id,
            'details': details,
        })

    def _update_employee_job(self, record):
        """تحديث وظيفة الموظف بناءً على الحقل الذي تم إدخاله."""
        if record.admitting_doctor_id:
            doctor_job = self.env['jobs'].search([('name', '=', 'دكتور')], limit=1)
            if doctor_job:
                record.admitting_doctor_id.jobid = doctor_job.id
        if record.admitting_employee_id:
            employee_job = self.env['jobs'].search([('name', '=', 'موظف')], limit=1)
            if employee_job:
                record.admitting_employee_id.jobid = employee_job.id
        if record.discharging_doctor_id:
            doctor_job = self.env['jobs'].search([('name', '=', 'دكتور')], limit=1)
            if doctor_job:
                record.discharging_doctor_id.jobid = doctor_job.id
        if record.discharging_employee_id:
            employee_job = self.env['jobs'].search([('name', '=', 'موظف')], limit=1)
            if employee_job:
                record.discharging_employee_id.jobid = employee_job.id
    #___________________________________________________END________________________________________________________

    bed_no_id = fields.Many2one('bed', string='Bed') # السرير
    room =fields.Many2one(related='bed_no_id.room_id' , readonly=False) # وربطة مع العرفة
    #___________________________طريقة الدخول
    admission_method = fields.Selection(
        selection=[
            ('حوادث', 'حوادث'),
            ('عيادات', 'عيادات'),
            ('محول من مستشفى', 'محول من مستشفى')
        ],
        string='Admission Method'
    )
    # القسم العلاجي
    treatment_department_id = fields.Many2one('treatment.department', string='Treatment Department',required=True)

       #__________________الحالة عند الخروج  
    discharge_status = fields.Selection(
        selection=[
            ('شفي', 'شفي'),
            ('تحسن', 'تحسن'),
            ('لم يتحسن', 'لم يتحسن'),
            ('احالة', 'احالة'),
            ('وفاة قبل 48 ساعة', 'وفاة قبل 48 ساعة'),
            ('وفاة بعد 48 ساعة', 'وفاة بعد 48 ساعة')
        ],
        string='Discharge Status'
    )
    #_____________________الحالة الاجتماعية 

    #_________________________START_____________________العنوان______________________
    address_id = fields.Many2one('neighborhood', string='Address')#___الحي  
    address_directorate_id = fields.Many2one(related='address_id.directorate_id' ,readonly=False)#___المديرية
    address_governorate_id = fields.Many2one(related='address_directorate_id.governorate_id' , readonly=False)#___المحافظة

    address_display = fields.Selection(selection=lambda self: self._get_address_display_selection(),string='Nationality Display', compute='_compute_display_fields',inverse='_inverse_address_display', readonly=False)
    directorate_display = fields.Selection(selection=lambda self: self._get_directorate_display_selection(),string='Nationality Display', compute='_compute_display_fields',inverse='_inverse_directorate_display', readonly=False)
    governorate_display = fields.Selection(selection=lambda self: self._get_governorate_display_selection(),string='Nationality Display', compute='_compute_display_fields',inverse='_inverse_governorate_display', readonly=False)

    def _get_address_display_selection(self):
        if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
            result=[]
            sel=self.env['neighborhood'].search([])
            for a in sel:
                result.append((a.name,a.name))
            return result
        else:  # إذا كان المستخدم موظفًا
            result=[]
            sel=self.env['neighborhood'].search([])
            for a in sel:
                result.append((a.name,a.name))
            result.append(("**********","**********"))
            return result
    def _get_directorate_display_selection(self):
        if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
            result=[]
            sel=self.env['directorate'].search([])
            for a in sel:
                result.append((a.name,a.name))
            return result
        else:  # إذا كان المستخدم موظفًا
            result=[]
            sel=self.env['directorate'].search([])
            for a in sel:
                result.append((a.name,a.name))
            result.append(("**********","**********"))
            return result
    def _get_governorate_display_selection(self):
        if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
            result=[]
            sel=self.env['governorate'].search([])
            for a in sel:
                result.append((a.name,a.name))
            return result
        else:  # إذا كان المستخدم موظفًا
            result=[]
            sel=self.env['governorate'].search([])
            for a in sel:
                result.append((a.name,a.name))
            result.append(("**********","**********"))
            return result
    def _inverse_address_display(self):
        for record in self:
            if record.nationality_display != "**********":
                neighborhood = self.env['neighborhood'].search([('name', '=', record.address_display)], limit=1)
                if neighborhood:
                    record.address_id = neighborhood.id
    def _inverse_directorate_display(self):
        for record in self:
            if record.nationality_display != "**********":
                directorate = self.env['directorate'].search([('name', '=', record.directorate_display)], limit=1)
                if directorate:
                    record.address_directorate_id = directorate.id
    def _inverse_governorate_display(self):
        for record in self:
            if record.nationality_display != "**********":
                governorate = self.env['governorate'].search([('name', '=', record.governorate_display)], limit=1)
                if governorate:
                    record.address_governorate_id = governorate.id
    @api.onchange('address_id','address_directorate_id')
    def onchange_address_id(self):
        if self.address_id and self.address_id.directorate_id.name:
            self.address_directorate_id = self.address_id.directorate_id
        if self.address_directorate_id  and self.address_directorate_id.governorate_id.name:
            self.guardian_address_governorate_id = self.address_directorate_id.governorate_id
    #_________________رمز الكود للعنوان كامل___________
    address_code = fields.Char(
        string="code",
        compute="_address_code",
        store=True  # اختياري: لتخزين القيمة في قاعدة البيانات
        ,readonly=True
    )
    #____________دالة لجمع جميع اكواد العناوين مع بعض
    @api.depends('address_id.code', 'address_directorate_id.code','address_governorate_id.code')
    def _address_code(self):
        for record in self:
            if record.patient_id:
                # حساب المجموع من الحقول في نموذج Patients
                record.address_code =(record.address_governorate_id.code if record.address_governorate_id.code else " ")+'\\'+(record.address_directorate_id.code if record.address_directorate_id.code else "")+'\\'+(record.address_id.code if record.address_id.code else "")
            else:
                record.address_code = ""
    #______________________________END____________________________________
    #___________بيانات المرافق____START___________________________________
    guardian_id = fields.Many2one("guardians")#____اسم المرافق____
    guardian_phnoe = fields.Char(related='guardian_id.phone_num', readonly=False)#___رقم المرافق___
    guardian_relationship = fields.Many2one(related='guardian_id.relationship_id' ,readonly=False)#___صلة القرابة____ 

    guardian_phnoe_display = fields.Char(string='guardian_phnoe_display', compute='_compute_display_fields',inverse='_inverse_guardian_phnoe_display', readonly=False)
    guardian_relationship_display = fields.Selection(selection=lambda self: self._get_guardian_relationship_display_selection(),string='guardian_relationship_display', compute='_compute_display_fields',inverse='_inverse_guardian_relationship_display', readonly=False)
    
    guardian_address_id = fields.Many2one(related='guardian_id.address_id' ,readonly=False)#___الحي___
    guardian_address_directorate_id = fields.Many2one(related='guardian_id.address_directorate_id' ,readonly=False)#___المديرية___
    guardian_address_governorate_id = fields.Many2one(related='guardian_id.address_governorate_id' ,readonly=False)#___المحافظة___

    guardian_address_display = fields.Selection(selection=lambda self: self._get_address_display_selection(),string='Nationality Display', compute='_compute_display_fields',inverse='_inverse_guardian_address_display', readonly=False)
    guardian_directorate_display = fields.Selection(selection=lambda self: self._get_directorate_display_selection(),string='Nationality Display', compute='_compute_display_fields',inverse='_inverse_guardian_directorate_display', readonly=False)
    guardian_governorate_display = fields.Selection(selection=lambda self: self._get_governorate_display_selection(),string='Nationality Display', compute='_compute_display_fields',inverse='_inverse_guardian_governorate_display', readonly=False)
    def _inverse_guardian_address_display(self):
        for record in self:
            if record.nationality_display != "**********":
                neighborhood = self.env['neighborhood'].search([('name', '=', record.guardian_address_display)], limit=1)
                if neighborhood:
                    record.guardian_address_id = neighborhood.id
    def _inverse_guardian_directorate_display(self):
        for record in self:
            if record.nationality_display != "**********":
                directorate = self.env['directorate'].search([('name', '=', record.guardian_directorate_display)], limit=1)
                if directorate:
                    record.guardian_address_directorate_id = directorate.id
    def _inverse_guardian_governorate_display(self):
        for record in self:
            if record.nationality_display != "**********":
                governorate = self.env['governorate'].search([('name', '=', record.guardian_governorate_display)], limit=1)
                if governorate:
                    record.guardian_address_governorate_id = governorate.id
    @api.onchange('guardian_address_id','guardian_address_directorate_id')
    def _onchange_address_id(self):
        if self.guardian_address_id and self.guardian_address_id.directorate_id.name:
            self.guardian_address_directorate_id = self.guardian_address_id.directorate_id
        if self.guardian_address_directorate_id  and self.guardian_address_directorate_id.governorate_id.name:
            self.guardian_address_governorate_id = self.guardian_address_directorate_id.governorate_id
    #______________________________END____________________________________
    #التشخيص
    diagnoses_id = fields.One2many('diagnoses.rel','admission_id',readonly=True)
    #diagnoses_selection=fields.Selection(selection=lambda self: self._get_diagnoses_selection(),inverse='_inverse_diagnoses_selection',string='diagnoses', store=False)
    #diagnoses_selection_2=fields.Selection(selection=lambda self: self._get_diagnoses_selection(),inverse='_inverse_diagnoses_selection_2',string='diagnoses', store=False)
    diagnoses = fields.One2many('diagnoses','admission',store=False,inverse='_inverse_diagnoses_selection')
    diagnoses_2 = fields.One2many('diagnoses','admission',store=False,inverse='_inverse_diagnoses_selection_2')
    #العمليات
    pat_surgeries_id=fields.One2many('pat.surgeries','admission_id',readonly=True)
    #surgeries_selection=fields.Selection(selection=lambda self: self._get_surgeries_selection(),inverse='_inverse_surgeries_selection',string='diagnoses', store=False)
    surgeries_selection=fields.One2many('surgeries','admission',store=False,inverse='_inverse_surgeries_selection')
    #معلومات المريض الاساسية
    patient_id = fields.Many2one('patients', string='Patient',required=True)#_______اسم المريض
    patient_date_of_birth = fields.Date(related='patient_id.date_of_birth', string='Date of Birth' ,readonly=False,required=True)#___تاريخ ميلاد المريض
    patient_phone_num = fields.Char(related='patient_id.phone_num', string='Phone Number',readonly=False)#___رقم هاتف المريض
    patient_gender_id = fields.Selection(related='patient_id.gender_id', string='sex',readonly=False, required=True)#___جنس المريض
    patient_nationality_id = fields.Many2one(related='patient_id.nationality_id', string='nationality',readonly=False,required=True)#____جنسية المريض
    patient_number = fields.Char(string='Patient Number', compute='_compute_display_fields',inverse='_inverse_patient_number',  readonly=False)
      #_____________________الحالة الاجتماعية 
    marital_status_id = fields.Many2one('marital.status', string='Marital Status')
    @api.model
    def _get_gender_selection(self):
        if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
            return [("ذكر","ذكر"),("انثى","انثى")]
        else:  # إذا كان المستخدم موظفًا
            return [("**********","**********"),("ذكر","ذكر"),("انثى","انثى")]
    def _get_marital_status_selection(self):
        if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
            return [("متزوج", "متزوج"), ("أعزب", "أعزب"), ("مطلق", "مطلق"), ("أرمل", "أرمل")]
        else:  # إذا كان المستخدم موظفًا
            return [("**********","**********"),("أعزب", "أعزب"),("متزوج", "متزوج"),  ("مطلق", "مطلق"), ("أرمل", "أرمل")]
    def _get_guardian_relationship_display_selection(self):
        if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
            return [('والد', 'والد'), ('زوج', 'زوج'), ('أخ', 'أخ'), ('ابن', 'ابن'),('جد', 'جد'), ('عم', 'عم'), ('خال', 'خال'), ('لا يوجد علاقة قرابة', 'لا يوجد علاقة قرابة')]
        else:  # إذا كان المستخدم موظفًا
            return [("**********","**********"),('والد', 'والد'), ('زوج', 'زوج'), ('أخ', 'أخ'), ('ابن', 'ابن'),('جد', 'جد'), ('عم', 'عم'), ('خال', 'خال'), ('لا يوجد علاقة قرابة', 'لا يوجد علاقة قرابة')]
        
    def _get_nationality_display_selection(self):
        if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
            result=[]
            sel=self.env['nationality'].search([])
            for a in sel:
                result.append((a.name,a.name))
            return result
        else:  # إذا كان المستخدم موظفًا
            result=[]
            sel=self.env['nationality'].search([])
            for a in sel:
                result.append((a.name,a.name))
            result.append(("**********","**********"))
            return result
    def _get_diagnoses_selection(self):
            result=[]
            sel=self.env['diagnoses'].search([])
            for a in sel:
                result.append((a.name,a.name))
            return result
    def _get_surgeries_selection(self):
            result=[]
            sel=self.env['surgeries'].search([])
            for a in sel:
                result.append((a.name,a.name))
            return result

    gender_display = fields.Selection(
        selection=lambda self: self._get_gender_selection(),
        string='Gender Display',
        compute='_compute_display_fields',
        inverse='_inverse_gender_display',
        store=False
    )
    nationality_display = fields.Selection(selection=lambda self: self._get_nationality_display_selection(),string='Nationality Display', compute='_compute_display_fields',inverse='_inverse_nationality_display', readonly=False)
    marital_status_display = fields.Selection(selection=lambda self: self._get_marital_status_selection(),string='marital status', compute='_compute_display_fields',inverse='_inverse_marital_status_display', readonly=False)

    @api.depends('patient_phone_num', 'patient_nationality_id','patient_gender_id','marital_status_id')
    def _compute_display_fields(self):
        for record in self:
            if self.env.user.has_group('hospital.manager_group'):  # إذا كان المستخدم مديرًا
                record.patient_number = record.patient_phone_num
                record.gender_display = record.patient_gender_id
                record.nationality_display = record.patient_nationality_id.name
                record.marital_status_display = record.marital_status_id.name
                record.guardian_phnoe_display = record.guardian_phnoe
                record.guardian_relationship_display = record.guardian_relationship.name
                record.address_display = record.address_id.name
                record.directorate_display = record.address_directorate_id.name
                record.governorate_display = record.address_governorate_id.name
                record.guardian_address_display = record.guardian_address_id.name
                record.guardian_directorate_display = record.guardian_address_directorate_id.name
                record.guardian_governorate_display = record.guardian_address_governorate_id.name

            else:  # إذا كان المستخدم موظفًا
                record.patient_number = "**********" if record.patient_phone_num else ""
                record.gender_display = "**********" if record.patient_gender_id else "" # لا تُظهر القيمة الحقيقية
                record.nationality_display = "**********" if record.patient_nationality_id else ""
                record.marital_status_display = "**********" if record.marital_status_id else ""
                record.guardian_phnoe_display = "**********" if record.guardian_phnoe else ""
                record.guardian_relationship_display = "**********" if record.guardian_relationship else ""
                record.address_display = "**********" if record.address_id else ""
                record.directorate_display = "**********" if record.address_directorate_id else ""
                record.governorate_display = "**********" if record.address_governorate_id else ""
                record.guardian_address_display = "**********" if record.guardian_address_id else ""
                record.guardian_directorate_display = "**********" if record.guardian_address_directorate_id else ""
                record.guardian_governorate_display = "**********" if record.guardian_address_governorate_id else ""

    def _inverse_patient_number(self):
        for record in self:
            if record.patient_number != "**********":
                record.patient_phone_num = record.patient_number

    def _inverse_gender_display(self):
       for record in self:
            if record.gender_display in ['ذكر', 'انثى']:  # التحقق من صحة القيمة
                record.patient_gender_id = record.gender_display
            elif record.gender_display != "**********" :
                raise ValidationError("القيمة المدخلة للجنس غير صالحة!")

    def _inverse_nationality_display(self):
        for record in self:
            if record.nationality_display != "**********":
                nationality = self.env['nationality'].search([('name', '=', record.nationality_display)], limit=1)
                if nationality:
                    record.patient_nationality_id = nationality.id
                else:
                    raise ValidationError("الجنسية غير صالحة!")
                
    def _inverse_marital_status_display(self):
        for record in self:
            if record.marital_status_display in ["متزوج", "أعزب", "مطلق","أرمل"]:
                marital_status = self.env['marital.status'].search([('name', '=', record.marital_status_display)], limit=1)
                if marital_status:
                    record.marital_status_id = marital_status.id 
                      
            elif record.gender_display != "**********" :
                raise ValidationError("القيمة المدخلة للحالة غير صالحة!")

    def _inverse_guardian_phnoe_display(self):
        for record in self:
            if record.guardian_phnoe_display != "**********":
                record.guardian_phnoe = record.guardian_phnoe_display if  record.guardian_phnoe_display else ""

    def _inverse_guardian_relationship_display(self):
        for record in self:
            if record.guardian_relationship_display in ['والد','زوج','أخ','ابن','جد','عم','خال','لا يوجد علاقة قرابة']:
                marital_status = self.env['relationship.type'].search([('name', '=', record.guardian_relationship_display)], limit=1)
                print(marital_status)
                if marital_status:
                    record.guardian_relationship = marital_status
                    
    def _inverse_diagnoses_selection(self):
        for record in self:
            if record.diagnoses:
                for diagnosis in record.diagnoses:
                    # البحث عن التشخيص المحدد
                    if not diagnosis:
                        raise ValidationError("التشخيص المحدد غير موجود.")

                    # البحث عن نوع التشخيص "مبدئي"
                    type_initial = self.env['diagnoses.type'].search([('name', '=', 'مبدئي')], limit=1)
                    if not type_initial:
                        raise ValidationError("الرجاء تعيين نوع التشخيص 'مبدئي' في جدول أنواع التشخيصات.")

                    # التحقق من وجود تشخيص مبدئي سابق في diagnoses.rel
                    existing_initial_diag = record.diagnoses_id.filtered(
                        lambda r: r.diagnoses_type_id.name == 'مبدئي'
                    )

                    if existing_initial_diag:
                        # إذا وُجد تشخيص مبدئي، أضف التشخيص الجديد إليه
                        existing_initial_diag.diagnoses_id = [(4, diagnosis.id)]
                    else:
                        # إذا لم يُوجد، أنشئ سجلًا جديدًا من النوع مبدئي
                        self.env['diagnoses.rel'].create({
                            'admission_id': record.id,
                            'diagnoses_id': [(4, diagnosis.id)],
                            'diagnoses_type_id': type_initial.id,
                        })
                record.diagnoses = False
    def diagnoses_selection_delet(self):
        for record in self:
                # التحقق من وجود تشخيص مبدئي سابق في diagnoses.rel
                existing_initial_diag = record.diagnoses_id.filtered(
                    lambda r: r.diagnoses_type_id.name == 'مبدئي'
                )

                if existing_initial_diag:
                    # إذا وُجد تشخيص مبدئي، أضف التشخيص الجديد إليه
                    existing_initial_diag.diagnoses_id =False

                # مسح الحقل بعد الإضافة
                record.diagnoses = False
    def diagnoses_selection_delet_2(self):
        for record in self:
                # التحقق من وجود تشخيص مبدئي سابق في diagnoses.rel
                existing_initial_diag = record.diagnoses_id.filtered(
                    lambda r: r.diagnoses_type_id.name == 'نهائي'
                )

                if existing_initial_diag:
                    # إذا وُجد تشخيص مبدئي، أضف التشخيص الجديد إليه
                    existing_initial_diag.diagnoses_id =False

                # مسح الحقل بعد الإضافة
                record.diagnoses_2 = False

    def _inverse_diagnoses_selection_2(self):
        for record in self:
            if record.diagnoses_2:
                # البحث عن التشخيص المحدد
                for diagnosis in record.diagnoses_2:
                    if not diagnosis:
                        raise ValidationError("التشخيص المحدد غير موجود.")

                    # البحث عن نوع التشخيص "مبدئي"
                    type_initial = self.env['diagnoses.type'].search([('name', '=', 'نهائي')], limit=1)
                    if not type_initial:
                        raise ValidationError("الرجاء تعيين نوع التشخيص 'مبدئي' في جدول أنواع التشخيصات.")

                    # التحقق من وجود تشخيص مبدئي سابق في diagnoses.rel
                    existing_initial_diag = record.diagnoses_id.filtered(
                        lambda r: r.diagnoses_type_id.name == 'نهائي'
                    )

                    if existing_initial_diag:
                        # إذا وُجد تشخيص مبدئي، أضف التشخيص الجديد إليه
                        existing_initial_diag.diagnoses_id = [(4, diagnosis.id)]
                    else:
                        # إذا لم يُوجد، أنشئ سجلًا جديدًا من النوع مبدئي
                        self.env['diagnoses.rel'].create({
                            'admission_id': record.id,
                            'diagnoses_id': [(4, diagnosis.id)],
                            'diagnoses_type_id': type_initial.id,
                        })

                # مسح الحقل بعد الإضافة
                record.diagnoses_2 = False
    def _inverse_surgeries_selection(self):
        for record in self:
            for surgeries in record.surgeries_selection:
                if record.surgeries_selection:
                    # البحث عن التشخيص المحدد
                    if not surgeries:
                        raise ValidationError("التشخيص المحدد غير موجود.")

                    else:
                        # إذا لم يُوجد، أنشئ سجلًا جديدًا من النوع مبدئي
                        self.env['pat.surgeries'].create({
                            'admission_id': record.id,
                            'surgeries_id':  surgeries.id,
                        })

                    # مسح الحقل بعد الإضافة
                    record.surgeries_selection = False
                
    def surgeries_selection_delet(self):
        for record in self:
                if record.pat_surgeries_id:
                    # إذا وُجد تشخيص مبدئي، أضف التشخيص الجديد إليه
                    record.pat_surgeries_id.surgeries_id =False

                # مسح الحقل بعد الإضافة
                record.surgeries_selection = False


    #قيد لمنع تكرار رقم الملف
    _sql_constraints = [
        ('unique_admissions_id','UNIQUE(admissions_id)','يجب ان يكون رقم الملف فريد')
    ]
    #________قيد لمنع ان يكون هناك اكثر من تشخيصين للملف_______
    @api.constrains('diagnoses_id')
    def _check_diagnoses_id(self):
        for rec in self:
            if  len(rec.diagnoses_id) > 2:  # التحقق من None أو 0 أو أرقام سالبة
                raise ValidationError("لا يمكن اضافة اكثر من تشخيصين")
    #__________قيد للتحقق من السجل اذا تم انشائة قبل 24 ساعة فلا يمكن للموظف التعديل علية______________        
    @api.constrains('write_date')
    def _check_modification_time(self):
        for record in self:
            # التحقق من انتماء المستخدم إلى مجموعة الموظفين المخصصة
            if self.env.user.has_group('hospital.employee_group'):
                current_time = fields.Datetime.now()
                time_difference = current_time - record.create_date
                
                if time_difference > timedelta(hours=24):
                    raise ValidationError("لا يمكنك تعديل هذا السجل بعد مرور 24 ساعة على إنشائه.")  

    def action_archive_old_records(self):
        """
        وظيفة لأرشفة جميع السجلات التي مضى عليها أكثر من 24 ساعة.
        """
        # الحصول على الوقت الحالي
        current_time = fields.Datetime.now()

        # البحث عن السجلات التي مضى عليها أكثر من 24 ساعة وحالتها نشطة
        old_records = self.search([
            ('create_date', '<=', current_time - timedelta(hours=24)),
            ('active', '=', True)  # السجلات النشطة فقط
        ])

        # تحديث حقل active إلى False لأرشفة السجلات
        old_records.write({'active': False})

        if old_records:
            old_records.write({'active': False})
            # إشعار نجاح (أخضر)
            message_type = 'success'
            message = f'تم أرشفة {len(old_records)} سجل بنجاح.'
        else:
            # إشعار تحذير (أصفر)
            message_type = 'warning'
            message = 'لا يوجد سجلات مؤهلة للأرشفة.'
    
        # عرض رسالة تأكيد
        self.env['bus.bus']._sendone(
        self.env.user.partner_id,
        'simple_notification',
        {
            'title': 'نجاح!',
            'message': message,
            'type': message_type,
            'sticky': False,
        }
        )