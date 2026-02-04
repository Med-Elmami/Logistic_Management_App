from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from datetime import datetime, time

from django.contrib.auth import get_user_model
# Bon usage pour récupérer le modèle d'utilisateur personnalisé


class SessionYearModel(models.Model):
    id = models.AutoField(primary_key=True)
    session_start_year = models.DateField()
    session_end_year = models.DateField()
    objects = models.Manager()



# Overriding the Default Django Auth User and adding One More Field (user_type)
class CustomUser(AbstractUser):
    user_type_data = ((1, "HOD"), (2, "Staff"), (3, "Student"), (4, "Scolarite"))
    user_type = models.CharField(default=1, choices=user_type_data, max_length=10)

    groups = models.ManyToManyField(
        Group,
        verbose_name=('groups'),
        blank=True,
        help_text=(
            'The groups this user belongs to. A user will get all permissions '
            'granted to each of their groups.'
        ),
        related_name="customuser_groups", # <-- Nom modifié pour éviter le conflit
        related_query_name="customuser_group_query", # <-- Nom modifié
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name=('user permissions'),
        blank=True,
        help_text=('Specific permissions for this user.'),
        related_name="customuser_user_permissions", # <-- Nom modifié
        related_query_name="customuser_permission_query", # <-- Nom modifié
    )
    def __str__(self):
        return self.username
#CustomUser = get_user_model() 

class AdminHOD(models.Model):
    id = models.AutoField(primary_key=True)
    admin = models.OneToOneField(CustomUser, on_delete = models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class Staffs(models.Model):
    id = models.AutoField(primary_key=True)
    admin = models.OneToOneField(CustomUser, on_delete = models.CASCADE)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()

    def __str__(self):
        # C'est important pour afficher le nom complet du professeur
        return self.admin.first_name + " " + self.admin.last_name


class Courses(models.Model):
    id = models.AutoField(primary_key=True)
    course_name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()

    # def __str__(self):
	#     return self.course_name



class Subjects(models.Model):
    id =models.AutoField(primary_key=True)
    subject_name = models.CharField(max_length=255)
    course_id = models.ForeignKey(Courses, on_delete=models.CASCADE, default=1) #need to give defauult course
    staff_id = models.ForeignKey(Staffs, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()



class Students(models.Model):
    id = models.AutoField(primary_key=True)
    admin = models.OneToOneField(CustomUser, on_delete = models.CASCADE)
    gender = models.CharField(max_length=50)
    profile_pic = models.FileField()
    address = models.TextField()
    matricule = models.CharField(max_length=6, unique=True, null=True, blank=True)
    course_id = models.ForeignKey(Courses, on_delete=models.DO_NOTHING, default=1)
    session_year_id = models.ForeignKey(SessionYearModel, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class Attendance(models.Model):
    # Subject Attendance
    id = models.AutoField(primary_key=True)
    subject_id = models.ForeignKey(Subjects, on_delete=models.DO_NOTHING)
    attendance_date = models.DateField()
    session_year_id = models.ForeignKey(SessionYearModel, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class AttendanceReport(models.Model):
    # Individual Student Attendance
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.DO_NOTHING)
    attendance_id = models.ForeignKey(Attendance, on_delete=models.CASCADE)
    status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class LeaveReportStudent(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    leave_date = models.CharField(max_length=255)
    leave_message = models.TextField()
    leave_status = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class Planning(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    #date = models.DateField()
    date = models.DateField(null=True, blank=True) # Ou models.DateTimeField(null=True, blank=True)
    course_id = models.ForeignKey(Courses, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    DAY_CHOICES = [
        ('Lundi', 'Lundi'),
        ('Mardi', 'Mardi'),
        ('Mercredi', 'Mercredi'),
        ('Jeudi', 'Jeudi'),
        ('Vendredi', 'Vendredi'),
        ('Samedi', 'Samedi'),
        ('Dimanche','Dimanche'),
    ]

    TIME_SLOT_CHOICES = [
        ('08h:30 - 10h:30', '08h:30 - 10h:30'),
        ('10h:30 - 12h:30', '10h:30 - 12h:30'),
        ('12h:30 - 14h:00', '12h:30 - 14h:00'),
        ('14h:00 - 16h:00', '14h:00 - 16h:00'),
        ('16h:00 - 18h:00', '16h:00 - 18h:00'),
    ]

    day = models.CharField(max_length=20, choices=DAY_CHOICES)
    time_slot = models.CharField(max_length=20, choices=TIME_SLOT_CHOICES)
    subject = models.CharField(max_length=255)
    course_id = models.ForeignKey(Courses, on_delete=models.CASCADE)
    class_type = models.CharField(max_length=50, default='lecture',
                                  choices=[('lecture', 'Lecture'), ('TD', 'TD'), ('TP', 'TP')])
    professor = models.ForeignKey(Staffs, on_delete=models.SET_NULL, null=True, blank=True)
    location = models.CharField(max_length=255, blank=True, null=True) # Rendre null=True pour les enregistrements existants

    ''''
    def save(self, *args, **kwargs):
        # Peupler start_time et end_time à partir de time_slot lors de la sauvegarde
        if self.time_slot and not (self.start_time and self.end_time):
            start_str, end_str = self.time_slot.split('-')
            self.start_time = datetime.strptime(start_str, '%H:%M').time()
            self.end_time = datetime.strptime(end_str, '%H:%M').time()
        super().save(*args, **kwargs)

    '''
    
    def __str__(self):
        return f"{self.course_id.course_name} - {self.day} {self.time_slot} - {self.subject}"





class Scolarite(models.Model):
    id = models.AutoField(primary_key=True)
    admin = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()

    def __str__(self):
        return self.admin.first_name + " " + self.admin.last_name



class DemandeScolarite(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    
    TYPE_DOC_CHOICES = [
        ('ATTESTATION', 'Attestation de scolarité'),
        ('EGALISATION', 'Égalisation de document'),
        ('INSCRIPTION', 'Dossier d\'inscription'),
        ('RELEVE', 'Relevé de notes'),
    ]
    type_document = models.CharField(max_length=50, choices=TYPE_DOC_CHOICES)
    
    message_etudiant = models.TextField(blank=True)
    fichier_etudiant = models.FileField(upload_to='demandes_scolarite/depots/', null=True, blank=True)
    
    # Gestion par la scolarité
    STATUS_CHOICES = [
        ('EN_ATTENTE', 'En attente'),
        ('EN_COURS', 'En cours de préparation'),
        ('PRET', 'Prêt / Signé'),
        ('TERMINE', 'Récupéré'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='EN_ATTENTE')
    fichier_reponse = models.FileField(upload_to='demandes_scolarite/reponses/', null=True, blank=True)
    date_rendez_vous = models.DateTimeField(null=True, blank=True)
    notes_scolarite = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)






class LeaveReportStaff(models.Model):
    id = models.AutoField(primary_key=True)
    staff_id = models.ForeignKey(Staffs, on_delete=models.CASCADE)
    leave_date = models.CharField(max_length=255)
    leave_message = models.TextField()
    leave_status = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class FeedBackStudent(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    feedback = models.TextField()
    feedback_reply = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class FeedBackStaffs(models.Model):
    id = models.AutoField(primary_key=True)
    staff_id = models.ForeignKey(Staffs, on_delete=models.CASCADE)
    feedback = models.TextField()
    feedback_reply = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()





class ExamSubjectSubmission(models.Model):
    id = models.AutoField(primary_key=True)
    subject = models.ForeignKey(Subjects, on_delete=models.CASCADE)
    professor = models.ForeignKey(Staffs, on_delete=models.CASCADE)
    exam_title = models.CharField(max_length=255)
    subject_file = models.FileField(upload_to='exam_subjects/', null=True, blank=True) # Rendre le fichier optionnel si le dépôt est d'abord "Non Déposé"
    submission_date = models.DateTimeField(auto_now_add=True)
    
    # Nouveaux statuts pour le dépôt des sujets
    STATUS_CHOICES = [
        ('Non Déposé', 'Non Déposé'), # Le sujet n'a pas encore été reçu physiquement ou validé
        ('Déposé', 'Déposé'),         # Le sujet a été reçu et est officiellement déposé
    ]
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Non Déposé')
    notes = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"Sujet: {self.exam_title} - {self.subject.subject_name} par {self.professor.admin.first_name}"



class ExamCorrectionTracking(models.Model):
    id = models.AutoField(primary_key=True)
    subject = models.ForeignKey(Subjects, on_delete=models.CASCADE)
    professor = models.ForeignKey(Staffs, on_delete=models.CASCADE)
    exam_date = models.DateField()
    total_copies = models.IntegerField()
    corrected_copies = models.IntegerField(default=0)
    
    # Nouveaux statuts pour la correction des copies
    CORRECTION_STATUS_CHOICES = [
        ('N\'est pas pris', 'N\'est pas pris'), # Les copies n'ont pas encore été prises en charge par le prof
        ('En correction', 'En correction'),    # Les copies sont en cours de correction
        ('Terminé', 'Terminé'),                # La correction est terminée
    ]
    status = models.CharField(max_length=50, choices=CORRECTION_STATUS_CHOICES, default='N\'est pas pris')
    last_updated = models.DateTimeField(auto_now=True)
    
    def percentage_corrected(self):
        if self.total_copies > 0:
            return (self.corrected_copies / self.total_copies) * 100
        return 0
    
    def __str__(self):
        return f"Correction: {self.subject.subject_name} - Prof: {self.professor.admin.first_name} - Statut: {self.status}"







'''''

class NotificationStudent(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    #message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()


class NotificationStaffs(models.Model):
    id = models.AutoField(primary_key=True)
    stafff_id = models.ForeignKey(Staffs, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()
'''

class StudentResult(models.Model):
    id = models.AutoField(primary_key=True)
    student_id = models.ForeignKey(Students, on_delete=models.CASCADE)
    subject_id = models.ForeignKey(Subjects, on_delete=models.CASCADE)
    subject_exam_marks = models.FloatField(default=0)
    subject_assignment_marks = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = models.Manager()
    def __str__(self):
        return f"{self.Students.AdminHOD.first_name} {self.Students.AdminHOD.last_name} - {self.subject.subject_name}"

    # OPTIONAL: Add a method to the model itself for reusability
    def calculate_and_set_status(self):
        final_grade = (self.exam_marks * 3 + self.assignment_marks * 2) / 5
        if final_grade >= 10:
            self.status = "Validé"
        else:
            self.status = "Non validé"


#Creating Django Signals

# It's like trigger in database. It will run only when Data is Added in CustomUser model

@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        if instance.user_type == 1:
            AdminHOD.objects.create(admin=instance)
        if instance.user_type == 2:
            Staffs.objects.create(admin=instance)
        if instance.user_type == 3:
            # Note: assurez-vous que l'ID 1 existe en BDD pour Courses et SessionYear avant de tester
            Students.objects.create(admin=instance, course_id=Courses.objects.get(id=1), session_year_id=SessionYearModel.objects.get(id=1), address="", profile_pic="", gender="")
        if instance.user_type == 4:
            Scolarite.objects.create(admin=instance)

@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
    if instance.user_type == 1:
        instance.adminhod.save()
    if instance.user_type == 2:
        instance.staffs.save()
    if instance.user_type == 3:
        instance.students.save()
    if instance.user_type == 4:
        instance.scolarite.save()
    


