import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .forms import *

from hospital_app.forms import AppointmentForm, PrescriptionForm
from hospital_app.models import LoginTable, UserModel, Doctor, Appointment, Diagnosis, Medication, Allergy, Treatment, \
    BillingStatement, HealthResource, MedicalHistory, TreatmentPlan, Location, Resource, Department


# Create your views here.

def register_doc(request):
    if request.method=='POST':
        username=request.POST.get('username')
        password=request.POST.get('password')
        password1 = request.POST.get('password1')
        email = request.POST.get('email')
        specialization=request.POST.get('specialization')
        number = request.POST.get('number')
        age = request.POST.get('age')
        gender=request.POST.get('gender')


        if password1!=password1:
            messages.info(request,"Password do not matched!")
            return redirect('register')
        user=User.objects.create_user(username=username,password=password)
        user.is_active=False
        user.save()

        table=LoginTable(
            name=username,
            password=password,
            password1=password1,
            type='doctor',

        )
        table.save()

        profile=Doctor(
            name=username,
            password=password,
            password1=password1,
            specialization=specialization,
            age=age,
            email=email,
            number=number,
            gender=gender,

        )
        profile.save()
        return redirect('login')

    return render(request,"register_doc.html")

def register(request):
    if request.method=='POST':
        username=request.POST.get('username')
        password=request.POST.get('password')
        password1 = request.POST.get('password1')
        email = request.POST.get('email')
        number = request.POST.get('number')
        age = request.POST.get('age')
        gender=request.POST.get('gender')


        if password1!=password1:
            messages.info(request,"Password do not matched!")
            return redirect('register')
        user=User.objects.create_user(username=username,password=password)
        user.is_active=False
        user.save()

        table=LoginTable(
            name=username,
            password=password,
            password1=password1,
            type='patient',

        )
        table.save()

        profile=UserModel(
            name=username,
            password=password,
            password1=password1,
            age=age,
            email=email,
            number=number,
            gender=gender,

        )
        profile.save()
        return redirect('login')

    return render(request,"register.html")

def login(request):
    if request.method=='POST':
        username=request.POST['username']
        password=request.POST['password']
        user=LoginTable.objects.filter(name=username,password=password,type='patient').exists()
        try:
            if user is not None:
                user_details=LoginTable.objects.get(name=username,password=password)
                user_name=user_details.name
                type=user_details.type
                print(type,'type')
                if type=='patient':
                    request.session['username'] = user_name
                    return redirect('index')
                elif type=='doctor':
                    request.session['username'] =user_name
                    return redirect('doctor')
                elif type=='admin':
                    request.session['username']=user_name
                    return redirect('admin')
        except:
            messages.error(request,"Invalid roll")
    return render(request,"login.html")



def logout_view(request):
    logout(request)
    return redirect('login')

def patient_view(request):
    user_name=request.session['username']
    return render(request,'patient.html',{'username':user_name})


def doctor_view(request):
    patients = UserModel.objects.all()
    user_name=request.session['username']

    return render(request,'doctor/doctor.html',{'username':user_name,'patients':patients})

def index(request):
    user_name = request.session['username']
    doctors=Doctor.objects.all()
    user=get_object_or_404(User,username=user_name)
    appointments=Appointment.objects.filter(patient=user)


    return render(request,'index.html',{'username':user_name,'user':user,"doctors":doctors,'appointments':appointments})


def create_appointment(request):
    if request.method=='POST':
        patient=request.session['username']
        doctor=request.POST['doctor']
        date=request.POST['date']
        number=request.POST['number']
        time=request.POST['time']
        reason=request.POST['reason']
        age=request.POST['age']
        doctor = get_object_or_404(Doctor, name=doctor)
        app=Appointment(
            patient=patient,
            doctor=doctor,
            date=date,
            number=number,
            time=time,
            reason=reason,
            age=age,
        )
        app.save()
        return redirect('index')

def update_appointment(request):
    if request.method == 'POST':
        appointment = Appointment.objects.get(id=request.POST['id'])
        # appointment.patient = request.POST['patient']
        appointment.doctor = Doctor.objects.get(id=request.POST['doctor'])
        appointment.date = request.POST['date']
        appointment.number = request.POST['number']
        appointment.time = request.POST['time']
        appointment.reason = request.POST['reason']
        appointment.age = request.POST['age']
        appointment.save()
        return redirect('index')

def remove_appointment(request,id):
    if request.method=='POST':
        appointment=get_object_or_404(Appointment,id=id)
        appointment.delete()

    return redirect('index')


def medical_records_view(request,username):


    patient=get_object_or_404(LoginTable,name=username)

    if id is None:
        return redirect('login')
    else:
        print(patient,"patient")

        diagnoses=Diagnosis.objects.filter(patient=patient)
        medications=Medication.objects.filter(patient=patient)
        allergies =Allergy.objects.filter(patient=patient)
        treatments =Treatment.objects.filter(patient=patient)

        context = {
            'diagnoses': diagnoses,
            'medications': medications,
            'allergies': allergies,
            'treatments': treatments,
            'patient':patient,
        }
    return render(request,"medical_records.html",context)

stripe.api_key = settings.STRIPE_SECRET_KEY

def create_checkout_session(request, billing_id):
    billing = BillingStatement.objects.get(id=billing_id)
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'usd',
                'product_data': {
                    'name': f'Billing Statement #{billing.id}',
                },
                'unit_amount': int(billing.amount_due * 100),  # in cents
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url=request.build_absolute_uri(reverse('success',kwargs={'id': billing.id})) ,
        cancel_url=request.build_absolute_uri(reverse('cancel')),
    )
    return redirect(session.url)

def billing_list(request):
    username=request.session['username']
    user=get_object_or_404(UserModel,name=username)
    billing_statements = BillingStatement.objects.filter(user=user.id)
    return render(request, 'billing_list.html', {'billing_statements': billing_statements})

def success(request,id):
    username=request.session['username']
    user=get_object_or_404(UserModel,name=username)
    statement=get_object_or_404(BillingStatement,id=id)
    statement.is_paid=True
    statement.save()

    return render(request,'success.html',{'username':username,'st':statement})


def cancel(request):
    return render(request,'cancel.html')

def health_resources(request):
    resources = HealthResource.objects.all().order_by('-uploaded_at')
    return render(request, 'resources.html', {'resources': resources})

def patient_detail(request,id):
    username = request.session['username']
    patient=get_object_or_404(UserModel,id=id)
    history=MedicalHistory.objects.filter(patient=patient)
    treatments=TreatmentPlan.objects.filter(patient=patient)
    return render(request,'doctor/patient_detail.html',{
        'patient':patient,
    'history':history,
    'treatments':treatments,
    'username':username})

def appointments(request):
    username=request.session['username']
    user=get_object_or_404(Doctor,name=username)
    appointments=Appointment.objects.filter(doctor=user)
    return render(request,'doctor/appointments.html',{'username':username,'user':user,'appointments':appointments})


def prescribe_medicine(request):
    doctor_name = request.session.get('username')  # Assuming login
    doctor = Doctor.objects.get(name=doctor_name)

    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.doctor = doctor
            prescription.save()
            # optionally send email to pharmacy
            return redirect('prescription_success')
    else:
        form = PrescriptionForm()

    return render(request, 'doctor/prescribe.html', {'form': form,'doctor':doctor_name})

def prescription_success(request):
    return render(request,'doctor/prescription_success.html')

def admin_view(request):
    username = request.session.get('username')

    return render(request,'admin/admin.html',{'username':username})
def admin_patients(request):
    patients = UserModel.objects.all()
    return render(request,'admin/patients.html',{'patients':patients})

def admin_doctors(request):
    doctors=Doctor.objects.all()

    return render(request,'admin/doctors.html',{'doctors':doctors})

def admin_doctor_detail(request,id):
    doctor=get_object_or_404(Doctor,id=id)

    return render(request,'admin/doctor_detail.html',{
        'doctor':doctor})

def admin_patient_detail(request,id):
    patient= get_object_or_404(UserModel, id=id)
    return render(request,'admin/patient_detail.html',{'patient':patient})

def delete_patient(request,id):
    patient=get_object_or_404(UserModel,id=id)
    patient.delete()
    return redirect('admin_patients')
def delete_doctor(request,id):
    doctor=get_object_or_404(Doctor,id=id)
    doctor.delete()
    return redirect('admin_doctors')

def update_patient(request,patient_id):
    patient = get_object_or_404(UserModel, id=patient_id)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('admin_patient_detail',id=patient.id)
    else:
        form = PatientForm(instance=patient)
    return render(request, 'admin/update_patient.html', {'form': form, 'patient': patient})

def update_doctor(request,doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == 'POST':
        form = DoctorForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            return redirect('admin_doctor_detail',id=doctor.id)
    else:
        form = DoctorForm(instance=doctor)
    return render(request, 'admin/update_doctor.html', {'form': form, 'doctor': doctor})

def facility_dashboard(request):
    locations = Location.objects.prefetch_related('departments__resources')
    return render(request, 'admin/facilities.html', {'locations': locations})
def fac_detail(request,id):
    location=get_object_or_404(Location,id=id)
    return render(request,'admin/fac_detail.html',{'location':location})

def delete_resource(request,id):
    resource=get_object_or_404(Resource,id=id)
    dep_id=resource.department.location.id
    location=get_object_or_404(Location,id=dep_id)
    resource.delete()
    return redirect('fac_detail',id=location.id)
def delete_dep(request,id):
    dept=get_object_or_404(Department,id=id)
    dep_id = dept.location.id
    location=get_object_or_404(Location,id=dep_id)

    dept.delete()
    return redirect('fac_detail',id=location.id)

def delete_location(request,id):
    loc=get_object_or_404(Location,id=id)
    loc.delete()
    return redirect('facility_dashboard')

def admin_appointments(request):
    appointments=Appointment.objects.all()
    status_choices = Appointment.STATUS_CHOICES
    return render(request,'admin/appointments.html',{'appointments':appointments,'status_choices':status_choices})

def update_appointment_status(request,id):
    if request.method=='POST':
        appointment=get_object_or_404(Appointment,id=id)
        appointment.status=request.POST['status']
        appointment.save()
        return redirect('admin_appointments')

def admin_remove_appointment(request,id):
    appointment=get_object_or_404(Appointment,id=id)
    appointment.delete()
    return redirect('admin_appointments')

def create_billing(request):
    if request.method=='POST':
        form=BillingForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin_billing_list')
    else:
        form = BillingForm
    return render(request,'admin/create_billing.html',{'form': form})

def admin_billing_list(request):
    bills=BillingStatement.objects.all()
    return render(request,'admin/billing_list.html',{'bills':bills})

def create_location(request):
    if request.method == 'POST':
        form = LocationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('facility_dashboard')  # replace with your success URL
    else:
        form = LocationForm()
    return render(request, 'admin/create_location.html', {'form': form})


def create_department(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('facility_dashboard')
    else:
        form = DepartmentForm()
    return render(request, 'admin/create_department.html', {'form': form})


def create_resource(request):
    if request.method == 'POST':
        form = ResourceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('facility_dashboard')
    else:
        form = ResourceForm()
    return render(request, 'admin/create_resource.html', {'form': form})


def create_health_resource(request):
    if request.method == 'POST':
        form = HealthResourceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('admin')  # Replace with your success URL or view name
    else:
        form = HealthResourceForm()

    return render(request, 'admin/create_health_resource.html', {'form': form})

def add_medical_history(request):
    if request.method == 'POST':
        form = MedicalHistoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('doctor')  # change to your URL
    else:
        form = MedicalHistoryForm()
    return render(request, 'doctor/add_medical_history.html', {'form': form})

def add_treatment_plan(request):
    if request.method == 'POST':
        form = TreatmentPlanForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('doctor')
    else:
        form = TreatmentPlanForm()
    return render(request, 'doctor/add_treatment_plan.html', {'form': form})


def create_medical_records(request, patient_id):
    patient = LoginTable.objects.get(id=patient_id)

    if request.method == 'POST':
        diag_form = DiagnosisForm(request.POST)
        med_form = MedicationForm(request.POST)
        allergy_form = AllergyForm(request.POST)
        treatment_form = TreatmentForm(request.POST)

        if all([diag_form.is_valid(), med_form.is_valid(), allergy_form.is_valid(), treatment_form.is_valid()]):
            diagnosis = diag_form.save(commit=False)
            diagnosis.patient = patient
            diagnosis.save()

            medication = med_form.save(commit=False)
            medication.patient = patient
            medication.save()

            allergy = allergy_form.save(commit=False)
            allergy.patient = patient
            allergy.save()

            treatment = treatment_form.save(commit=False)
            treatment.patient = patient
            treatment.save()

            messages.success(request, "All records saved successfully.")
            return redirect('admin')  # Change to your actual success URL
    else:
        diag_form = DiagnosisForm()
        med_form = MedicationForm()
        allergy_form = AllergyForm()
        treatment_form = TreatmentForm()

    context = {
        'diag_form': diag_form,
        'med_form': med_form,
        'allergy_form': allergy_form,
        'treatment_form': treatment_form,
        'patient': patient,
    }
    return render(request, 'admin/create_medical_records.html', context)