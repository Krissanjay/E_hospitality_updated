from django.contrib.auth.models import User
from django.db import models

# Create your models here.



class LoginTable(models.Model):
    name=models.CharField(max_length=200)
    password=models.CharField(max_length=200)
    password1=models.CharField(max_length=200)
    type = models.CharField(max_length=200)


    def __str__(self):
        return '{}'.format(self.name)

class UserModel(models.Model):
    name=models.CharField(max_length=200)
    password=models.CharField(max_length=200)
    password1=models.CharField(max_length=200)
    gender=models.CharField(max_length=100, null=True, blank=True)
    email = models.CharField(max_length=200)
    number = models.IntegerField()
    age = models.IntegerField()

    def __str__(self):
        return '{}'.format(self.name)




class Doctor(models.Model):
    name = models.CharField(max_length=200)
    specialization = models.CharField(max_length=200)
    password = models.CharField(max_length=200)
    password1 = models.CharField(max_length=200)
    gender = models.CharField(max_length=100, null=True, blank=True)
    email = models.CharField(max_length=200)
    number = models.IntegerField()
    age = models.IntegerField()

    def __str__(self):
        return '{}'.format(self.name)

class Appointment(models.Model):
    patient=models.CharField(max_length=200)
    doctor=models.ForeignKey(Doctor,on_delete=models.CASCADE)
    date=models.DateField()
    number=models.IntegerField()
    age=models.IntegerField()
    time=models.TimeField()
    reason=models.TextField()
    STATUS_CHOICES=[
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    ]
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')


    def __str__(self):
        return f"{self.patient} with {self.doctor.name} on {self.date} at {self.time}"


#Medical records
class Diagnosis(models.Model):
    patient = models.ForeignKey(LoginTable, on_delete=models.CASCADE)
    diagnosis = models.TextField()
    date = models.DateField()

class Medication(models.Model):
    patient = models.ForeignKey(LoginTable, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    dosage = models.CharField(max_length=100)
    prescribed_on = models.DateField()

class Allergy(models.Model):
    patient = models.ForeignKey(LoginTable, on_delete=models.CASCADE)
    allergen = models.CharField(max_length=100)
    reaction = models.TextField()

class Treatment(models.Model):
    patient = models.ForeignKey(LoginTable, on_delete=models.CASCADE)
    description = models.TextField()
    date = models.DateField()

# Billing

class BillingStatement(models.Model):
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE)
    date_issued = models.DateField()
    amount_due = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    due_date = models.DateField()
    description = models.TextField(blank=True)

class HealthResource(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=100, choices=[
        ('Nutrition', 'Nutrition'),
        ('Fitness', 'Fitness'),
        ('Mental Health', 'Mental Health'),
        ('Disease Prevention', 'Disease Prevention'),
        # Add more categories as needed
    ])
    resource_link = models.URLField(blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class MedicalHistory(models.Model):
    patient=models.ForeignKey(UserModel,on_delete=models.CASCADE)
    condition=models.CharField(max_length=200)
    diagnosis_date=models.DateField()
    notes=models.TextField(blank=True)

class TreatmentPlan(models.Model):
    patient=models.ForeignKey(UserModel,on_delete=models.CASCADE)
    treatment_description=models.TextField()
    start_date=models.DateField()
    end_date=models.DateField(null=True,blank=True)
    doctor_name=models.ForeignKey(Doctor,on_delete=models.CASCADE)

class Prescription(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(UserModel, on_delete=models.CASCADE)
    date_issued = models.DateField(auto_now_add=True)
    medication_name = models.CharField(max_length=200)
    dosage = models.CharField(max_length=100)
    instructions = models.TextField()
    pharmacy_email = models.EmailField(blank=True, null=True)  # optional

    def __str__(self):
        return f"{self.medication_name} for {self.patient.name}"


class Location(models.Model):
    name=models.CharField(max_length=200)
    address=models.TextField()
    city=models.CharField(max_length=100)
    state=models.CharField(max_length=100)

    def __str__(self):
        return self.name

class Department(models.Model):

    name=models.CharField(max_length=200)
    location=models.ForeignKey(Location,on_delete=models.CASCADE,related_name='departments')

    def __str__(self):
        return f"{self.name} - {self.location.name}"

class Resource(models.Model):

    name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='resources')

    def __str__(self):
        return f"{self.name} ({self.quantity}) in {self.department.name}"