from django.contrib import admin

from hospital_app.models import  Location,Department,Resource,Prescription,LoginTable,MedicalHistory,TreatmentPlan,UserModel,Treatment,Allergy,Medication,Doctor,Appointment,Diagnosis,BillingStatement,HealthResource

# Register your models here.

admin.site.register(LoginTable)
admin.site.register(UserModel)
admin.site.register(Doctor)
admin.site.register(Appointment)
admin.site.register(Diagnosis)
admin.site.register(Medication)
admin.site.register(Allergy)
admin.site.register(Treatment)
admin.site.register(BillingStatement)
admin.site.register(HealthResource)
admin.site.register(MedicalHistory)
admin.site.register(TreatmentPlan)
admin.site.register(Prescription)
admin.site.register(Location)
admin.site.register(Department)
admin.site.register(Resource)



