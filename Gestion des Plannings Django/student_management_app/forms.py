from django import forms 
from django.forms import Form
from student_management_app.models import Courses,Staffs, SessionYearModel,Planning, CustomUser, Subjects, Students, Attendance, AttendanceReport


class DateInput(forms.DateInput):
    input_type = "date"


class AddStudentForm(forms.Form):
    email = forms.EmailField(label="Email", max_length=50, widget=forms.EmailInput(attrs={"class":"form-control"}))
    password = forms.CharField(label="Password", max_length=50, widget=forms.PasswordInput(attrs={"class":"form-control"}))
    first_name = forms.CharField(label="First Name", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))
    last_name = forms.CharField(label="Last Name", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))
    username = forms.CharField(label="Username", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))
    address = forms.CharField(label="Address", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))

    #For Displaying Courses
    try:
        courses = Courses.objects.all()
        course_list = []
        for course in courses:
            single_course = (course.id, course.course_name)
            course_list.append(single_course)
    except:
        course_list = []
    
    #For Displaying Session Years
    try:
        session_years = SessionYearModel.objects.all()
        session_year_list = []
        for session_year in session_years:
            single_session_year = (session_year.id, str(session_year.session_start_year)+" to "+str(session_year.session_end_year))
            session_year_list.append(single_session_year)
            
    except:
        session_year_list = []
    
    gender_list = (
        ('Male','Male'),
        ('Female','Female')
    )
    
    course_id = forms.ChoiceField(label="Course", choices=course_list, widget=forms.Select(attrs={"class":"form-control"}))
    gender = forms.ChoiceField(label="Gender", choices=gender_list, widget=forms.Select(attrs={"class":"form-control"}))
    session_year_id = forms.ChoiceField(label="Session Year", choices=session_year_list, widget=forms.Select(attrs={"class":"form-control"}))
    # session_start_year = forms.DateField(label="Session Start", widget=DateInput(attrs={"class":"form-control"}))
    # session_end_year = forms.DateField(label="Session End", widget=DateInput(attrs={"class":"form-control"}))
    profile_pic = forms.FileField(label="Profile Pic", required=False, widget=forms.FileInput(attrs={"class":"form-control"}))



class EditStudentForm(forms.Form):
    email = forms.EmailField(label="Email", max_length=50, widget=forms.EmailInput(attrs={"class":"form-control"}))
    first_name = forms.CharField(label="First Name", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))
    last_name = forms.CharField(label="Last Name", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))
    username = forms.CharField(label="Username", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))
    address = forms.CharField(label="Address", max_length=50, widget=forms.TextInput(attrs={"class":"form-control"}))

    #For Displaying Courses
    try:
        courses = Courses.objects.all()
        course_list = []
        for course in courses:
            single_course = (course.id, course.course_name)
            course_list.append(single_course)
    except:
        course_list = []

    #For Displaying Session Years
    try:
        session_years = SessionYearModel.objects.all()
        session_year_list = []
        for session_year in session_years:
            single_session_year = (session_year.id, str(session_year.session_start_year)+" to "+str(session_year.session_end_year))
            session_year_list.append(single_session_year)
            
    except:
        session_year_list = []

    
    gender_list = (
        ('Male','Male'),
        ('Female','Female')
    )
    
    course_id = forms.ChoiceField(label="Course", choices=course_list, widget=forms.Select(attrs={"class":"form-control"}))
    gender = forms.ChoiceField(label="Gender", choices=gender_list, widget=forms.Select(attrs={"class":"form-control"}))
    session_year_id = forms.ChoiceField(label="Session Year", choices=session_year_list, widget=forms.Select(attrs={"class":"form-control"}))
    # session_start_year = forms.DateField(label="Session Start", widget=DateInput(attrs={"class":"form-control"}))
    # session_end_year = forms.DateField(label="Session End", widget=DateInput(attrs={"class":"form-control"}))
    profile_pic = forms.FileField(label="Profile Pic", required=False, widget=forms.FileInput(attrs={"class":"form-control"}))

class PlanningForm(forms.ModelForm):
    class Meta:
        model = Planning
        fields = ['course_id', 'day', 'time_slot', 'subject','professor', 'class_type', 'location', 'title', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Appliquer des classes Bootstrap et autres personnalisations
        for field_name, field in self.fields.items():
            self.fields['professor'].queryset = Staffs.objects.all().order_by('admin__first_name')
            field.widget.attrs['class'] = 'form-control'
            if field_name == 'course_id':
                self.fields['course_id'].queryset = Courses.objects.all().order_by('course_name')
            
            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] += ' custom-select'
            # Vous pouvez ajouter d'autres conditions pour DateInput, FileInput etc.
            


# student_management_app/forms.py

from django import forms
from student_management_app.models import Courses, Staffs, SessionYearModel, Planning, Subjects, Students, Attendance, AttendanceReport # Assurez-vous d'importer tous les modèles nécessaires


# ... (Vos classes AddStudentForm, EditStudentForm, PlanningForm existantes) ...

# 1. Formulaire pour choisir la date, le cours et la session pour marquer l'assiduité
class AttendanceForm(forms.Form):
    # Pour afficher les sessions
    try:
        session_years = SessionYearModel.objects.all()
        session_year_list = []
        for session_year in session_years:
            single_session_year = (session_year.id, str(session_year.session_start_year)+" to "+str(session_year.session_end_year))
            session_year_list.append(single_session_year)
    except:
        session_year_list = []

    session_year_id = forms.ChoiceField(label="Année de Session", choices=session_year_list, widget=forms.Select(attrs={"class":"form-control"}))
    attendance_date = forms.DateField(label="Date d'Assiduité", widget=DateInput(attrs={"class":"form-control"}))
    
    # Le champ `subject` sera initialisé dynamiquement dans la vue, car il dépend du staff qui se connecte.
    subject_id = forms.ChoiceField(label="Matière", widget=forms.Select(attrs={"class":"form-control"}))

    def __init__(self, *args, **kwargs):
        staff_instance = kwargs.pop('staff_instance', None) 
        #staff_id = kwargs.pop('staff_instance', None) # Récupère le staff_id passé depuis la vue
        super(AttendanceForm, self).__init__(*args, **kwargs)
        print(f"\n--- DÉBOGAGE FORMULAIRE ASSIDUITÉ ---")
        print(f"1. staff_instance reçu: {staff_instance}")
        # Filtrer les matières enseignées par le staff connecté
        if staff_instance:
            print(f"2. ID du profil Staffs: {staff_instance.id}")
            print(f"3. Nom d'utilisateur de l'admin Staffs: {staff_instance.admin.username if staff_instance.admin else 'N/A'}")
            subjects = Subjects.objects.filter(staff_id=staff_instance.id)
            print(f"4. Requête exécutée: Subjects.objects.filter(staff_id={staff_instance.id})")
            print(f"5. Nombre de matières trouvées par la requête: {subjects.count()}")
       
            #staff = Staffs.objects.get(admin=staff_id)
            subjects = Subjects.objects.filter(staff_id=staff_instance.id) # Assurez-vous que votre modèle Subject a un champ staff_id
            subject_list = []
            for subject in subjects:
                subject_list.append((subject.id, subject.subject_name))
            self.fields['subject_id'].choices = subject_list

        else:
            subjects = Subjects.objects.none()
            print("2. staff_instance est None, aucune matière n'est interrogée.")


# 2. Formulaire pour marquer l'assiduité des étudiants (liste des étudiants avec checkboxes)
# Ce formulaire sera créé dynamiquement dans la vue
class MarkAttendanceForm(forms.Form):
    def __init__(self, *args, **kwargs):
        self.student_obj = kwargs.pop('student_obj') # Le Student Model instance
        self.attendance_id = kwargs.pop('attendance_id') # L'instance d'Attendance pour cette date/matière
        super(MarkAttendanceForm, self).__init__(*args, **kwargs)

        initial_status = False # Par défaut, absent
        # Vérifier si un rapport d'assiduité existe déjà pour cet étudiant et cette assiduité
        try:
            attendance_report = AttendanceReport.objects.get(student_id=self.student_obj, attendance_id=self.attendance_id)
            initial_status = attendance_report.status # Récupérer le statut existant
        except AttendanceReport.DoesNotExist:
            pass

        self.fields['status'] = forms.BooleanField(
            label=f"Présent ({self.student_obj.admin.first_name} {self.student_obj.admin.last_name})",
            required=False, # Il peut être non coché (absent)
            initial=initial_status,
            widget=forms.CheckboxInput(attrs={"class":"form-check-input"})
        )
        # Champ caché pour stocker l'ID de l'étudiant
        self.fields['student_id'] = forms.IntegerField(
            widget=forms.HiddenInput(),
            initial=self.student_obj.id
        )

# 3. Formulaire pour choisir les critères de visualisation du rapport d'assiduité
class AttendanceReportForm(forms.Form):
    try:
        session_years = SessionYearModel.objects.all()
        session_year_list = []
        for session_year in session_years:
            single_session_year = (session_year.id, str(session_year.session_start_year)+" to "+str(session_year.session_end_year))
            session_year_list.append(single_session_year)
    except:
        session_year_list = []

    session_year_id = forms.ChoiceField(label="Année de Session", choices=session_year_list, widget=forms.Select(attrs={"class":"form-control"}))
    
    # Matière et Cours peuvent être filtrés si besoin
    # Pour l'exemple, nous allons laisser tous les sujets pour l'instant
    try:
        subjects = Subjects.objects.all()
        subject_list = []
        for subject in subjects:
            subject_list.append((subject.id, subject.subject_name))
    except:
        subject_list = []
    
    subject_id = forms.ChoiceField(label="Matière", choices=subject_list, widget=forms.Select(attrs={"class":"form-control"}))