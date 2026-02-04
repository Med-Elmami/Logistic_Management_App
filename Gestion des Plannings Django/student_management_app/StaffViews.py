from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.contrib import messages
from django.core.files.storage import FileSystemStorage #To upload Profile Picture
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.core import serializers
from .models import Planning, Staffs, SessionYearModel
from .models import ExamCorrectionTracking, Subjects
import json
from django.contrib.auth.decorators import login_required, user_passes_test
from student_management_app.models import ExamCorrectionTracking, ExamSubjectSubmission, Subjects, Staffs 
from student_management_app.models import CustomUser, Staffs, Courses, Subjects, Students, SessionYearModel, Attendance, AttendanceReport, LeaveReportStaff, FeedBackStaffs, StudentResult


def staff_home(request):
    # Fetching All Students under Staff

    subjects = Subjects.objects.filter(staff_id=request.user.id)
    course_id_list = []
    for subject in subjects:
        course = Courses.objects.get(id=subject.course_id.id)
        course_id_list.append(course.id)
    
    final_course = []
    # Removing Duplicate Course Id
    for course_id in course_id_list:
        if course_id not in final_course:
            final_course.append(course_id)
    
    students_count = Students.objects.filter(course_id__in=final_course).count()
    subject_count = subjects.count()

    # Fetch All Attendance Count
    attendance_count = Attendance.objects.filter(subject_id__in=subjects).count()
    # Fetch All Approve Leave
    staff = Staffs.objects.get(admin=request.user.id)
    leave_count = LeaveReportStaff.objects.filter(staff_id=staff.id, leave_status=1).count()

    #Fetch Attendance Data by Subjects
    subject_list = []
    attendance_list = []
    for subject in subjects:
        attendance_count1 = Attendance.objects.filter(subject_id=subject.id).count()
        subject_list.append(subject.subject_name)
        attendance_list.append(attendance_count1)

    students_attendance = Students.objects.filter(course_id__in=final_course)
    student_list = []
    student_list_attendance_present = []
    student_list_attendance_absent = []
    for student in students_attendance:
        attendance_present_count = AttendanceReport.objects.filter(status=True, student_id=student.id).count()
        attendance_absent_count = AttendanceReport.objects.filter(status=False, student_id=student.id).count()
        student_list.append(student.admin.first_name+" "+ student.admin.last_name)
        student_list_attendance_present.append(attendance_present_count)
        student_list_attendance_absent.append(attendance_absent_count)

    context={
        "students_count": students_count,
        "attendance_count": attendance_count,
        "leave_count": leave_count,
        "subject_count": subject_count,
        "subject_list": subject_list,
        "attendance_list": attendance_list,
        "student_list": student_list,
        "attendance_present_list": student_list_attendance_present,
        "attendance_absent_list": student_list_attendance_absent
    }
    return render(request, "staff_template/staff_home_template.html", context)



def staff_take_attendance(request):
    subjects = Subjects.objects.filter(staff_id=request.user.id)
    session_years = SessionYearModel.objects.all()
    context = {
        "subjects": subjects,
        "session_years": session_years
    }
    return render(request, "staff_template/take_attendance_template.html", context)


def staff_apply_leave(request):
    staff_obj = Staffs.objects.get(admin=request.user.id)
    leave_data = LeaveReportStaff.objects.filter(staff_id=staff_obj)
    context = {
        "leave_data": leave_data
    }
    return render(request, "staff_template/staff_apply_leave_template.html", context)


def staff_apply_leave_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method")
        return redirect('staff_apply_leave')
    else:
        leave_date = request.POST.get('leave_date')
        leave_message = request.POST.get('leave_message')

        staff_obj = Staffs.objects.get(admin=request.user.id)
        try:
            leave_report = LeaveReportStaff(staff_id=staff_obj, leave_date=leave_date, leave_message=leave_message, leave_status=0)
            leave_report.save()
            messages.success(request, "Applied for Leave.")
            return redirect('staff_apply_leave')
        except:
            messages.error(request, "Failed to Apply Leave")
            return redirect('staff_apply_leave')


def staff_feedback(request):
    staff_obj = Staffs.objects.get(admin=request.user.id)
    feedback_data = FeedBackStaffs.objects.filter(staff_id=staff_obj)
    context = {
        "feedback_data":feedback_data
    }
    return render(request, "staff_template/staff_feedback_template.html", context)


def staff_feedback_save(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method.")
        return redirect('staff_feedback')
    else:
        feedback = request.POST.get('feedback_message')
        staff_obj = Staffs.objects.get(admin=request.user.id)

        try:
            add_feedback = FeedBackStaffs(staff_id=staff_obj, feedback=feedback, feedback_reply="")
            add_feedback.save()
            messages.success(request, "Feedback Sent.")
            return redirect('staff_feedback')
        except:
            messages.error(request, "Failed to Send Feedback.")
            return redirect('staff_feedback')


# WE don't need csrf_token when using Ajax
@csrf_exempt
def get_students(request):
    # Getting Values from Ajax POST 'Fetch Student'
    subject_id = request.POST.get("subject")
    session_year = request.POST.get("session_year")

    # Students enroll to Course, Course has Subjects
    # Getting all data from subject model based on subject_id
    subject_model = Subjects.objects.get(id=subject_id)

    session_model = SessionYearModel.objects.get(id=session_year)

    students = Students.objects.filter(course_id=subject_model.course_id, session_year_id=session_model)

    # Only Passing Student Id and Student Name Only
    list_data = []

    for student in students:
        data_small={"id":student.admin.id, "name":student.admin.first_name+" "+student.admin.last_name}
        list_data.append(data_small)

    return JsonResponse(json.dumps(list_data), content_type="application/json", safe=False)




@csrf_exempt
def save_attendance_data(request):
    # Get Values from Staf Take Attendance form via AJAX (JavaScript)
    # Use getlist to access HTML Array/List Input Data
    student_ids = request.POST.get("student_ids")
    subject_id = request.POST.get("subject_id")
    attendance_date = request.POST.get("attendance_date")
    session_year_id = request.POST.get("session_year_id")

    subject_model = Subjects.objects.get(id=subject_id)
    session_year_model = SessionYearModel.objects.get(id=session_year_id)

    json_student = json.loads(student_ids)
    # print(dict_student[0]['id'])

    # print(student_ids)
    try:
        # First Attendance Data is Saved on Attendance Model
        attendance = Attendance(subject_id=subject_model, attendance_date=attendance_date, session_year_id=session_year_model)
        attendance.save()

        for stud in json_student:
            # Attendance of Individual Student saved on AttendanceReport Model
            student = Students.objects.get(admin=stud['id'])
            attendance_report = AttendanceReport(student_id=student, attendance_id=attendance, status=stud['status'])
            attendance_report.save()
        return HttpResponse("OK")
    except:
        return HttpResponse("Error")




def staff_update_attendance(request):
    subjects = Subjects.objects.filter(staff_id=request.user.id)
    session_years = SessionYearModel.objects.all()
    context = {
        "subjects": subjects,
        "session_years": session_years
    }
    return render(request, "staff_template/update_attendance_template.html", context)

@csrf_exempt
def get_attendance_dates(request):
    

    # Getting Values from Ajax POST 'Fetch Student'
    subject_id = request.POST.get("subject")
    session_year = request.POST.get("session_year_id")

    # Students enroll to Course, Course has Subjects
    # Getting all data from subject model based on subject_id
    subject_model = Subjects.objects.get(id=subject_id)

    session_model = SessionYearModel.objects.get(id=session_year)

    # students = Students.objects.filter(course_id=subject_model.course_id, session_year_id=session_model)
    attendance = Attendance.objects.filter(subject_id=subject_model, session_year_id=session_model)

    # Only Passing Student Id and Student Name Only
    list_data = []

    for attendance_single in attendance:
        data_small={"id":attendance_single.id, "attendance_date":str(attendance_single.attendance_date), "session_year_id":attendance_single.session_year_id.id}
        list_data.append(data_small)

    return JsonResponse(json.dumps(list_data), content_type="application/json", safe=False)


@csrf_exempt
def get_attendance_student(request):
    # Getting Values from Ajax POST 'Fetch Student'
    attendance_date = request.POST.get('attendance_date')
    attendance = Attendance.objects.get(id=attendance_date)

    attendance_data = AttendanceReport.objects.filter(attendance_id=attendance)
    # Only Passing Student Id and Student Name Only
    list_data = []

    for student in attendance_data:
        data_small={"id":student.student_id.admin.id, "name":student.student_id.admin.first_name+" "+student.student_id.admin.last_name, "status":student.status}
        list_data.append(data_small)

    return JsonResponse(json.dumps(list_data), content_type="application/json", safe=False)


@csrf_exempt
def update_attendance_data(request):
    student_ids = request.POST.get("student_ids")

    attendance_date = request.POST.get("attendance_date")
    attendance = Attendance.objects.get(id=attendance_date)

    json_student = json.loads(student_ids)

    try:
        
        for stud in json_student:
            # Attendance of Individual Student saved on AttendanceReport Model
            student = Students.objects.get(admin=stud['id'])

            attendance_report = AttendanceReport.objects.get(student_id=student, attendance_id=attendance)
            attendance_report.status=stud['status']

            attendance_report.save()
        return HttpResponse("OK")
    except:
        return HttpResponse("Error")


def staff_profile(request):
    user = CustomUser.objects.get(id=request.user.id)
    staff = Staffs.objects.get(admin=user)

    context={
        "user": user,
        "staff": staff
    }
    return render(request, 'staff_template/staff_profile.html', context)


def staff_profile_update(request):
    if request.method != "POST":
        messages.error(request, "Invalid Method!")
        return redirect('staff_profile')
    else:
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        address = request.POST.get('address')

        try:
            customuser = CustomUser.objects.get(id=request.user.id)
            customuser.first_name = first_name
            customuser.last_name = last_name
            if password != None and password != "":
                customuser.set_password(password)
            customuser.save()

            staff = Staffs.objects.get(admin=customuser.id)
            staff.address = address
            staff.save()

            messages.success(request, "Profile Updated Successfully")
            return redirect('staff_profile')
        except:
            messages.error(request, "Failed to Update Profile")
            return redirect('staff_profile')



def staff_add_result(request):
    subjects = Subjects.objects.filter(staff_id=request.user.id)
    session_years = SessionYearModel.objects.all()
    context = {
        "subjects": subjects,
        "session_years": session_years,
    }
    return render(request, "staff_template/add_result_template.html", context)


def staff_add_result_save(request):
    if request.method != "POST":
        messages.error(request, "Méthode non valide.")
        return redirect('staff_add_result')
    else:
        student_admin_id = request.POST.get('student_list')
        assignment_marks_str = request.POST.get('assignment_marks') # Renommé pour clarté
        exam_marks_str = request.POST.get('exam_marks')             # Renommé pour clarté
        subject_id = request.POST.get('subject')

        try:
            # Récupérer les objets Student et Subject
            student_obj = Students.objects.get(admin=student_admin_id)
            subject_obj = Subjects.objects.get(id=subject_id)

            # Convertir les notes en float et gérer les cas où elles sont vides ou non numériques
            assignment_marks = float(assignment_marks_str) if assignment_marks_str else 0.0
            exam_marks = float(exam_marks_str) if exam_marks_str else 0.0

            # --- DÉBUT DE LA LOGIQUE DE CALCUL ET DE VALIDATION ---
            final_grade = (exam_marks * 3 + assignment_marks * 2) / 5

            if final_grade >= 10:
                status = "Validé"
            else:
                status = "Non validé"
            # --- FIN DE LA LOGIQUE DE CALCUL ET DE VALIDATION ---

            # Vérifier si le résultat de l'étudiant existe déjà pour cette matière
            check_exist = StudentResult.objects.filter(subject_id=subject_obj, student_id=student_obj).exists()

            if check_exist:
                # Mettre à jour le résultat existant
                result = StudentResult.objects.get(subject_id=subject_obj, student_id=student_obj)
                result.assignment_marks = assignment_marks # Assurez-vous que le nom du champ correspond à votre modèle
                result.exam_marks = exam_marks             # Assurez-vous que le nom du champ correspond à votre modèle
                result.final_grade = final_grade # Assigner la moyenne finale
                result.status = status # Mettre à jour le statut
                result.save()
                messages.success(request, "Résultat mis à jour avec succès!")
                return redirect('staff_add_result')
            else:
                # Créer un nouveau résultat
                rstudent_idesult = StudentResult(
                    student_id=student_obj,
                    subject_id=subject_obj,
                    exam_marks=exam_marks,
                    assignment_marks=assignment_marks,
                    status=status # Définir le statut lors de la création
                )
                result.save()
                messages.success(request, "Résultat ajouté avec succès!")
                return redirect('staff_add_result')
        except ValueError:
            # Gérer les erreurs si les notes ne sont pas des nombres valides
            messages.error(request, "Erreur: Veuillez entrer des notes numériques valides.")
            return redirect('staff_add_result')
        except Exception as e:
            # Gérer d'autres erreurs inattendues
            messages.error(request, f"Échec de l'ajout/mise à jour du résultat: {e}")
            return redirect('staff_add_result')

# Dans student_management_app/StaffViews.py

# Assurez-vous que ces imports sont en haut du fichier si ce n'est pas déjà le cas :
# from student_management_app.models import CustomUser, Staffs, Subjects, Students, SessionYearModel, Attendance, AttendanceReport, LeaveReportStaff, FeedBackStaffs, StudentResult, Courses

# ... (vos fonctions existantes) ...

def staff_view_attendance_report(request):
    # Logique pour afficher le rapport d'assiduité du personnel.
    # Un membre du personnel (staff) n'a pas directement d'assiduité à lui,
    # mais il peut voir l'assiduité des étudiants pour les matières qu'il enseigne.

    # Option 1: Afficher toutes les assiduités des étudiants pour les matières du staff
    # Ou Option 2: Permettre au staff de filtrer par matière et/ou année de session

    # Exemple pour afficher l'assiduité des étudiants que ce staff enseigne:
    staff_id = request.user.id # L'ID de l'utilisateur connecté (qui est un staff)
    staff_obj = Staffs.objects.get(admin=staff_id) # Obtenez l'objet Staff

    # Récupérer les matières enseignées par ce staff
    subjects_taught = Subjects.objects.filter(staff_id=staff_obj)

    attendance_data_for_display = []

    for subject in subjects_taught:
        # Récupérer toutes les séances d'assiduité pour cette matière
        attendances = Attendance.objects.filter(subject_id=subject).order_by('-attendance_date')

        for attendance_session in attendances:
            # Pour chaque séance, récupérer les rapports d'assiduité individuels
            reports = AttendanceReport.objects.filter(attendance_id=attendance_session)
            
            for report in reports:
                attendance_data_for_display.append({
                    'subject_name': subject.subject_name,
                    'attendance_date': attendance_session.attendance_date,
                    'student_name': report.student_id.admin.first_name + " " + report.student_id.admin.last_name,
                    'status': "Présent" if report.status else "Absent",
                    'session_year': attendance_session.session_year_id.session_start_year.year + " - " + attendance_session.session_year_id.session_end_year.year
                })

    context = {
        "page_title": "Rapport d'Assiduité des Étudiants",
        "attendance_records": attendance_data_for_display,
    }
    return render(request, "staff_template/staff_view_attendance_report.html", context)
    # ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    # N'oubliez pas de créer ce nouveau fichier HTML de template !


def staff_my_plannings(request):
    try:
        current_staff = Staffs.objects.get(admin=request.user)
    except Staffs.DoesNotExist:
        return render(request, 'staff_template/error_page.html', {'message': 'Compte professeur non trouvé.'})

    # Nous supprimons complètement la logique de récupération et de filtrage par SessionYearModel
    # car le planning est hebdomadaire et récurrent, basé uniquement sur les jours.

    # Récupérer tous les plannings pour ce professeur, sans filtre de date/session.
    # Ordonner par jour et ensuite par créneau horaire.
    plannings_query = Planning.objects.filter(
        professor=current_staff
    ).order_by('day', 'time_slot')

    # Ordre des jours pour l'affichage (important pour l'ordre Lundi, Mardi, etc.)
    days_order = [choice[0] for choice in Planning.DAY_CHOICES]

    # Organiser les plannings par jour pour faciliter l'itération dans le template
    weekly_planning_organized = {day: [] for day in days_order}

    for planning in plannings_query:
        if planning.day in weekly_planning_organized:
            weekly_planning_organized[planning.day].append(planning)
            
    context = {
        'page_title': "Mes Plannings",
        'weekly_planning_organized': weekly_planning_organized,
        'days_order': days_order,
    }
    return render(request, "staff_template/my_plannings.html", context)


@login_required
@user_passes_test(lambda user: user.user_type == "2") # S'assurer que seul le personnel peut accéder
def staff_correction_status(request):
    # Récupérer toutes les entrées de suivi de correction
    # Vous pouvez filtrer par le professeur connecté si vous voulez que chaque professeur ne voie que SES corrections
    # Par exemple : exam_corrections = ExamCorrectionTracking.objects.filter(professor=request.user.staffs).order_by('exam_date')
    # Pour l'instant, nous affichons toutes les corrections comme dans l'image de l'admin.
    exam_corrections = ExamCorrectionTracking.objects.all().order_by('exam_date')
    submitted_exams = ExamSubjectSubmission.objects.all().order_by('-submission_date') #
    context = {
        'exam_corrections': exam_corrections,
        'submitted_exams': submitted_exams, 
        'page_title': "État de Correction des Examens"
    }
    return render(request, "staff_template/correction_status.html", context)
