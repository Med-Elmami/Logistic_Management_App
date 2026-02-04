# from channels.auth import login, logout
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect, HttpResponse
from django.shortcuts import render,reverse, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.forms import formset_factory
from django.contrib import messages
from .models import Planning, Courses, Subjects, CustomUser, Staffs, Students, SessionYearModel 
from .forms import PlanningForm 
from django.conf import settings 
from django.contrib.auth.hashers import make_password
import os
from .models import Students, Subjects, Staffs, Attendance, AttendanceReport, SessionYearModel,DemandeScolarite
from .forms import AttendanceForm, MarkAttendanceForm, AttendanceReportForm

from django.db import IntegrityError 
from reportlab.pdfbase import pdfmetrics # Importez ceci
from reportlab.pdfbase.ttfonts import TTFont # Importez ceci
import arabic_reshaper
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import arabic_reshaper
from bidi.algorithm import get_display
from bidi.algorithm import get_display

from student_management_app.EmailBackEnd import EmailBackEnd




def home(request):
    return render(request, 'index.html')


def loginPage(request):
    return render(request, 'login.html')





def doLogin(request):
    if request.method != "POST":
        return HttpResponse("<h2>Méthode non autorisée</h2>")
    
    email = request.POST.get('email')
    password = request.POST.get('password')
    
    user = EmailBackEnd.authenticate(request, username=email, password=password)
    
    if user is not None:
        login(request, user)
        user_type = user.user_type
        
        # Mapping des types vers les URLs
        redirect_map = {
            '1': 'admin_home',
            '2': 'staff_home',
            '3': 'student_home',
            '4': 'scolarite_home',
        }
        
        # On récupère l'URL, sinon retour au login
        destination = redirect_map.get(user_type, 'login')
        if destination == 'login':
            messages.error(request, "Type d'utilisateur non reconnu.")
            
        return redirect(destination)
    
    # Si l'utilisateur est None (mauvais identifiants)
    messages.error(request, "Email ou mot de passe incorrect.")
    return redirect('login')



        # ... reste du code

def registerPage(request):
    """
    Rend la page HTML du formulaire d'inscription.
    """
    return render(request, 'register.html')

def do_register(request):
    """
    Traite la soumission du formulaire d'inscription.
    Crée un nouvel utilisateur CustomUser et un profil Staff/Student associé.
    """
    if request.method != 'POST':
        messages.error(request, "Méthode non autorisée pour cette action.")
        return redirect(reverse('register_page'))
    
    # Récupérer les données du formulaire
    first_name = request.POST.get('first_name')
    last_name = request.POST.get('last_name')
    email = request.POST.get('email')
    username = request.POST.get('username')
    password = request.POST.get('password')
    password_confirm = request.POST.get('password_confirm')
    user_type = request.POST.get('user_type')

    # Valider les mots de passe
    if password != password_confirm:
        messages.error(request, "Les mots de passe ne correspondent pas.")
        return redirect(reverse('register_page'))

    # Hasher le mot de passe (bien que make_password soit déjà utilisé par AbstractUser)
    # C'est une bonne pratique de s'assurer du hachage si on ne passe pas par create_user() ou set_password()
    # Dans ce cas, AbstractUser gère le hachage quand vous utilisez create_user.
    
    try:
        # Créer l'utilisateur CustomUser
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password, # Le mot de passe est automatiquement haché par create_user
            first_name=first_name,
            last_name=last_name,
            user_type=user_type # '2' pour Staff, '3' pour Student
        )
        user.save() # Le signal post_save va créer le profil Staffs ou Students

        # Si l'utilisateur est un étudiant, on doit définir course_id et session_year_id
        # Ces valeurs par défaut doivent exister dans votre base de données (id=1)
        if user_type == "3": # Étudiant
            default_course = Courses.objects.get(id=1) # Assurez-vous que le cours ID 1 existe
            default_session = SessionYearModel.objects.get(id=1) # Assurez-vous que la session ID 1 existe
            # Le signal create_user_profile gère déjà la création du profil Student
            # Il est important que le signal définisse ces valeurs par défaut ou qu'elles soient gérables
            # J'ajoute ici une vérification si le signal ne gère pas tout
            try:
                student_profile = Students.objects.get(admin=user)
                student_profile.course_id = default_course
                student_profile.session_year_id = default_session
                # Ajoutez d'autres champs par défaut si nécessaire, par exemple gender, profile_pic, address
                student_profile.gender = "" # Ou une valeur par défaut cohérente
                student_profile.profile_pic = "" # Chemin vide ou une image par défaut
                student_profile.address = "" # Adresse vide
                student_profile.save()
            except Students.DoesNotExist:
                 # Cela ne devrait pas arriver si le signal est correct, mais au cas où
                Students.objects.create(admin=user, course_id=default_course, 
                                        session_year_id=default_session, 
                                        gender="", profile_pic="", address="")


        messages.success(request, "Compte créé avec succès ! Vous pouvez maintenant vous connecter.")
        return redirect(reverse('login'))

    except IntegrityError:
        messages.error(request, "Nom d'utilisateur ou email déjà existant. Veuillez en choisir un autre.")
        return redirect(reverse('register_page'))
    except Exception as e:
        messages.error(request, f"Une erreur inattendue est survenue : {e}")
        return redirect(reverse('register_page'))
    


def get_user_details(request):
    if request.user != None:
        return HttpResponse("User: "+request.user.email+" User Type: "+request.user.user_type)
    else:
        return HttpResponse("Please Login First")


@login_required
def edit_planning_for_course(request, course_id):
    course = get_object_or_404(Courses, id=course_id)
    plannings_for_course = Planning.objects.filter(course_id=course).order_by('day', 'time_slot')
    form = PlanningForm(initial={'course_id': course_id}) # Pré-remplir le champ course_id
    
    days = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
    time_slots = ['08h:30 - 10h:30', '10h:30 - 12h:30', '12h:30 - 14h:00', '14h:00 - 16h:00', '16h:00 - 18h:00']

    context = {
        'course': course,
        'plannings': plannings_for_course,
        'form': form, # Formulaire pour ajouter/modifier un seul planning à la fois
        'days': days,
        'time_slots': time_slots,
        'page_title': f"Edit Planning for {course.course_name}"
        # 'formset': formset, # Pour la gestion avec formset_factory
    }
    return render(request, "hod_template/edit_planning_for_course.html", context)

@login_required
def manage_course_plannings(request): # <-- Assurez-vous que ce nom est exact
    courses = Courses.objects.all().order_by('course_name')
    context = {
        'courses': courses,
        'page_title': "Manage Plannings by Course"
    }
    return render(request, "hod_template/manage_course_plannings.html", context)



@login_required 
def manage_student_plannings(request):
    # Permet à l'admin de voir, ajouter, et modifier les plannings
    plannings = Planning.objects.all().order_by('day', 'time_slot', 'course_id__course_name')
    courses = Courses.objects.all().order_by('course_name')

    # Initialisation d'un formulaire vide pour l'ajout
    form = PlanningForm()

    context = {
        'plannings': plannings,
        'courses': courses,
        'form': form,
        'page_title': "Manage Student Plannings"
    }
    return render(request, "hod_template/manage_student_plannings.html", context)


@login_required
 # Redirige vers la page de gestion
def save_planning_for_course(request):
    
    if request.method != "POST":
        messages.error(request, "Méthode non autorisée.")
        return redirect(reverse('admin_home')) 

    form = PlanningForm(request.POST)
    if form.is_valid():
        try:
            planning = form.save(commit=False) # Ne sauvegarde pas encore pour pouvoir ajouter d'autres logiques
            # Si nécessaire, vous pouvez ajouter d'autres attributions ici avant de sauvegarder
            planning.save()
            messages.success(request, "Planning ajouté avec succès !")
            # Redirige vers la page de gestion des plannings pour ce cours
            return redirect(reverse('edit_planning_for_course', kwargs={'course_id': planning.course_id.id}))
        except Exception as e:
            messages.error(request, f"Erreur lors de l'ajout du planning : {e}")
            # En cas d'erreur, revenir à la page précédente avec l'ID du cours
            course_id_from_post = request.POST.get('course_id')
            if course_id_from_post:
                return redirect(reverse('edit_planning_for_course', kwargs={'course_id': course_id_from_post}))
            return redirect(reverse('admin_home')) # Redirection de secours
    else:
        messages.error(request, "Erreurs dans le formulaire de planning. Veuillez vérifier votre saisie.")
        # Si le formulaire est invalide, essayez de rediriger vers la page d'édition avec les erreurs
        course_id_from_post = request.POST.get('course_id')
        if course_id_from_post:
            # Idéalement, vous renverriez le formulaire avec les erreurs ici,
            # mais un redirect est plus simple pour l'exemple.
            return redirect(reverse('edit_planning_for_course', kwargs={'course_id': course_id_from_post}))
        return redirect(reverse('admin_home'))

@login_required

def edit_student_planning(request, planning_id):
    planning = get_object_or_404(Planning, id=planning_id)
    if request.method == "POST":
        form = PlanningForm(request.POST, instance=planning)
        if form.is_valid():
            form.save()
            messages.success(request, "Planning updated successfully!")
            return redirect('manage_student_plannings')
        else:
            messages.error(request, "Error updating planning. Please check your input.")
    else:
        form = PlanningForm(instance=planning)

    context = {
        'form': form,
        'planning_id': planning_id,
        'page_title': "Edit Planning",
        'planning': planning, # Passer le planning pour l'affichage des détails
    }
    return render(request, "hod_template/edit_student_planning.html", context) # Créez ce nouveau template


@login_required

def delete_student_planning(request, planning_id):
    planning = get_object_or_404(Planning, id=planning_id)
    try:
        planning.delete()
        messages.success(request, "Planning deleted successfully!")
    except Exception as e:
        messages.error(request, f"Error deleting planning: {e}")
    return redirect('manage_student_plannings')



@login_required
def student_view_plannings(request):
    try:
        # Tente de récupérer le profil étudiant associé à l'utilisateur connecté
        student = Students.objects.get(admin=request.user)
        student_course = student.course_id # Le cours auquel l'étudiant est inscrit
    except Students.DoesNotExist:
        messages.error(request, "Votre profil étudiant est introuvable. Veuillez contacter l'administration.")
        return redirect('student_home') # Redirige si le profil n'est pas trouvé


# --- VUE DE L'AFFICHAGE DU PLANNING POUR L'ÉTUDIANT ---
# Cette vue est pour le compte de l'étudiant lui-même

# student_management_app/StudentViews.py (ou dans views.py si c'est centralisé)
@login_required
@user_passes_test(lambda user: user.user_type == "3") # Vérifie si l'utilisateur est un étudiant
def student_view_plannings(request):
    try:
        student = request.user.students # Accède au profil étudiant lié
        student_course = student.course_id
    except Students.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect('student_home') # Rediriger vers un tableau de bord étudiant ou page d'erreur

    # Récupérer les plannings pour le cours (spécialité) de l'étudiant
    # Assurez-vous que le champ 'course_id' dans le modèle Planning est correctement lié
    # et que les plannings sont créés avec le bon course_id.
    plannings = Planning.objects.filter(course_id=student_course).order_by('day', 'time_slot')

    # Définir les jours et les créneaux horaires (doivent correspondre aux choix du modèle)
    days = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
    time_slots = ['08h:30 - 10h:30', '10h:30 - 12h:30', '12h:30 - 14h:00', '14h:00 - 16h:00', '16h:00 - 18h:00']

    context = {
        'plannings': plannings,
        'days': days,
        'time_slots': time_slots,
        'student_course_name': student_course.course_name, # Pour le titre
        'page_title': "My Schedule"
    }
    return render(request, "student_template/student_view_plannings.html", context)


def show_login(request):
    # Cette vue est pour afficher le formulaire de connexion GET
    return render(request, "login.html")

def logout_user(request):
    logout(request)
    return HttpResponseRedirect('/')


# student_management_app/views.py

# ... (vos imports existants) ...
from django.http import FileResponse # Pour renvoyer le PDF
from io import BytesIO # Pour stocker le PDF en mémoire
from reportlab.lib.pagesizes import letter, landscape # Pour la taille de la page (paysage pour un emploi du temps)
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,Image # Pour les éléments du PDF
from reportlab.lib import colors # Pour les couleurs du tableau
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT,TA_RIGHT
from reportlab.lib.units import inch

# ... (vos fonctions is_student, etc.) ...

# ... (vos autres vues) ...

@login_required
def export_planning_pdf(request):
    """
    Génère et exporte l'emploi du temps de l'étudiant connecté au format PDF.
    """
    try:
        student = Students.objects.get(admin=request.user)
        student_course = student.course_id
    except Students.DoesNotExist:
        messages.error(request, "Votre profil étudiant est introuvable. Impossible d'exporter le planning.")
        return redirect('student_home')

    plannings = Planning.objects.filter(course_id=student_course).order_by('day', 'time_slot', 'subject')

    # Définir les jours et les créneaux horaires (doivent correspondre exactement à votre logique)
    days = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
    time_slots = ['08h:30 - 10h:30', '10h:30 - 12h:30', '12h:30 - 14h:00', '14h:00 - 16h:00', '16h:00 - 18h:00']

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(letter)) # Page au format paysage
    styles = getSampleStyleSheet()

    ARABIC_FONT_FAMILY = 'AmiriFamily' # Un nom de famille arbitraire

    # Définissez les chemins vers les fichiers TTF pour chaque variante (Normal, Bold, Italic, BoldItalic)
    # Si vous n'avez que la version Regular, utilisez-la pour Normal, et les autres peuvent être null ou la même.
    # Il est FORTEMENT RECOMMANDÉ d'avoir les vrais fichiers pour Bold et Italic si vous comptez les utiliser.
    
    # Adaptez ces chemins à l'emplacement de vos fichiers .ttf
    font_dir = os.path.join(settings.BASE_DIR, 'static', 'fonts')
    
    # Assurez-vous que ces fichiers existent à ces chemins !
    amiri_regular_path = os.path.join(font_dir, 'Amiri-Regular.ttf')
    # Si vous avez des versions bold et italic, utilisez-les ici:
    amiri_bold_path = os.path.join(font_dir, 'Amiri-Bold.ttf') # Si vous avez Amiri-Bold.ttf
    amiri_italic_path = os.path.join(font_dir, 'Amiri-Italic.ttf') # Si vous avez Amiri-Italic.ttf
    
    # Enregistrez les polices individuelles
    try:
        pdfmetrics.registerFont(TTFont('Amiri-Regular', amiri_regular_path))
        if os.path.exists(amiri_bold_path):
            pdfmetrics.registerFont(TTFont('Amiri-Bold', amiri_bold_path))
        if os.path.exists(amiri_italic_path):
            pdfmetrics.registerFont(TTFont('Amiri-Italic', amiri_italic_path))
        print(f"DEBUG: Polices Amiri individuelles enregistrées.")
    except Exception as e:
        print(f"ERREUR: Impossible d'enregistrer les polices Amiri individuelles : {e}")
        # Gérer le cas où les polices ne sont pas trouvées/enregistrées, peut-être utiliser un fallback

    # Enregistrez la FAMILLE de polices
    try:
        pdfmetrics.registerFontFamily(
            ARABIC_FONT_FAMILY,
            normal='Amiri-Regular',
            bold='Amiri-Bold' if os.path.exists(amiri_bold_path) else 'Amiri-Regular', # Fallback au regular si pas de bold
            italic='Amiri-Italic' if os.path.exists(amiri_italic_path) else 'Amiri-Regular', # Fallback au regular si pas d'italic
            # boldItalic='Amiri-BoldItalic' # Si vous avez cette variante
        )
        print(f"DEBUG: Famille de police '{ARABIC_FONT_FAMILY}' enregistrée avec succès.")
    except Exception as e:
        print(f"ERREUR: Impossible d'enregistrer la famille de police '{ARABIC_FONT_FAMILY}' : {e}")
        # Si cette erreur persiste, il y a un problème fondamental avec l'enregistrement de la famille.





    header_style_left = ParagraphStyle(
        'HeaderLeft',
        parent=styles['Normal'],
        alignment=TA_LEFT,
        fontSize=10,
        leading=12,
        fontName='Helvetica'
    )
    header_style_center = ParagraphStyle(
        'HeaderCenter',
        parent=styles['Normal'],
        alignment=TA_CENTER,
        fontSize=10,
        leading=12,
        fontName='Helvetica'
    )
    header_style_right = ParagraphStyle(
        'HeaderRight',
        parent=styles['Normal'],
        alignment=TA_RIGHT,
        fontSize=10,
        leading=12,
        fontName='Helvetica'
    )
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['h1'],
        alignment=TA_CENTER,
        spaceAfter=14,
        fontSize=18,
        fontName='Helvetica-Bold'
    )
    subtitle_style = ParagraphStyle(
        'SubtitleStyle',
        parent=styles['h2'],
        alignment=TA_CENTER,
        spaceAfter=14,
        fontSize=14,
        fontName='Helvetica'
    )
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        alignment=TA_RIGHT,
        fontSize=10,
        fontName='Helvetica'
    )
    styles.add(ParagraphStyle(name='Small', parent=styles['Normal'], fontSize=8, leading=9))


    elements = []
    left_header = [
        Paragraph("Université de Nouakchott", header_style_left),
        Paragraph("Faculté des Sciences et Techniques", header_style_left),
        Paragraph("Service des affaires Académiques", header_style_left),
    ]
    logo_filename = 'download.jpg'
    # Logo (Assurez-vous que le chemin du logo est correct et accessible par Django)
    # Placez votre logo dans le dossier 'static' de votre app ou de votre projet.
    # Exemple: student_management_app/static/img/un_logo.png
    logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', logo_filename) # Chemin relatif au répertoire de base du projet
    try:
        logo = Image(logo_path, width=0.7 * inch, height=0.7 * inch) # Ajustez la taille
        # Le logo doit être dans le content d'une cellule pour être placé via Table
    except FileNotFoundError:
        logo = Paragraph("Logo", header_style_center) # Fallback si le logo n'est pas trouvé
        print(f"ATTENTION : Le fichier logo n'a pas été trouvé à {logo_path}")

    arabic_font_name = 'Amiri-Regular' # Nom que vous donnez à la police dans ReportLab
    arabic_font_path = os.path.join(settings.BASE_DIR, 'static', 'fonts', 'Amiri-Regular.ttf') # Chemin vers votre fichier .ttf
    if os.path.exists(arabic_font_path):
        try:
            pdfmetrics.registerFont(TTFont(arabic_font_name, arabic_font_path))
            print(f"DEBUG: Police arabe '{arabic_font_name}' enregistrée avec succès.")
        except Exception as e:
            print(f"ERREUR: Impossible d'enregistrer la police arabe '{arabic_font_name}' : {e}")
    else:
        print(f"ERREUR: Fichier de police arabe non trouvé à : {arabic_font_path}")
    
    header_style_right = ParagraphStyle(
        'HeaderRight',
        parent=styles['Normal'],
        alignment=TA_RIGHT, # Reste TA_RIGHT pour l'alignement global du paragraphe
        fontSize=10,
        leading=12,
        fontName=arabic_font_name,
    )

    # Partie droite de l'en-tête (en arabe si nécessaire, sinon en français)
    right_header = [
        # Pour le texte arabe, vous devrez vous assurer que ReportLab est configuré pour le Bidi et une police arabe.
        # Pour l'instant, je mets du texte latin.
        Paragraph("جامعة نواكشوط", header_style_right), # Exemple de texte arabe
        Paragraph("كلية العلوم والتقنيات", header_style_right),
        Paragraph("مصلحة الشؤون الأكاديمية", header_style_right),
    ]

    # Création du tableau pour l'en-tête
    # Largeurs de colonnes approximatives (ajuster si nécessaire)
    header_table_data = [
        [left_header, logo, right_header],
    ]
    header_table = Table(header_table_data, colWidths=[3.5*inch, 1*inch, 3.5*inch])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0), # Pas de padding interne si l'image est bien placée
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        # Supprimez les bordures si vous ne voulez pas de lignes autour de l'en-tête
        # ('GRID', (0,0), (-1,-1), 0.5, colors.black),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 0.2 * inch)) # Espace après l'en-tête

    # Ligne de séparation (facultatif, comme sur l'image)
    # elements.append(Paragraph('<hr/>', styles['Normal'])) # Requires HTML parser, simpler to draw a line directly
    # Pour une ligne horizontale, il faudrait utiliser un Flowable personnalisé ou dessiner directement sur le canvas.
    # Pour la simplicité ici, un spacer suffit.
    # Titre du document
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['h1'],
        alignment=TA_CENTER,
        spaceAfter=14
    )
    elements.append(Paragraph(f"Emploi du Temps - {student_course.course_name}", title_style))
    elements.append(Paragraph(f"Étudiant: {request.user.first_name} {request.user.last_name}", styles['h2']))
    elements.append(Spacer(1, 12))

    # Préparation des données du tableau
    # Première ligne des en-têtes (Créneau Horaire / Jour, puis les jours)
    table_data = [['Créneau Horaire / Jour'] + days]

    # Remplir les lignes avec les données de planning
    for time_slot in time_slots:
        row = [Paragraph(f"<b>{time_slot}</b>", styles['Normal'])] # Première cellule de la ligne : le créneau horaire
        for day in days:
            cell_content = []
            found_planning = False
            for planning in plannings:
                if planning.day == day and planning.time_slot == time_slot:
                    subject_text = f"<b>{planning.subject}</b>"
                    details_text = f"{planning.class_type if planning.class_type else ''}  à  {planning.location if planning.location else ''}"
                    professor_text = f"Prof: {planning.professor.admin.first_name} {planning.professor.admin.last_name}" if planning.professor else ''

                    cell_content.append(Paragraph(subject_text, styles['Normal']))
                    if details_text.strip():
                        cell_content.append(Paragraph(details_text, styles['Small'])) # Utiliser un style plus petit
                    if professor_text:
                        cell_content.append(Paragraph(professor_text, styles['Small']))
                    
                    found_planning = True
                    break # Supposons un seul planning par créneau/jour pour la simplicité, sinon enlever le break
            
            if not found_planning:
                row.append(Paragraph("", styles['Normal'])) # Cellule vide si pas de planning
            else:
                row.append(cell_content) # Ajouter le contenu de la cellule pour ce créneau/jour
        table_data.append(row)

    # Styles pour le tableau
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D3D3D3')), # En-têtes gris clair
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige), # Contenu beige
        ('GRID', (0, 0), (-1, -1), 1, colors.black), # Grille
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ])

    # Calcul de la largeur des colonnes
    # Une colonne pour les créneaux horaires, et 7 pour les jours
    col_widths = [100] + [(landscape(letter)[0] - 100 - 2 * doc.leftMargin) / 7] * 7 # Répartit la largeur restante

    table = Table(table_data, colWidths=col_widths)
    table.setStyle(table_style)

    elements.append(table)

    doc.build(elements)
    buffer.seek(0)
    
    # Renvoyer le PDF en tant que FileResponse
    return FileResponse(buffer, as_attachment=True, filename=f'emploi_du_temps_{request.user.last_name}.pdf')





@login_required 
def staff_take_attendance(request):
    print("--- DÉBUT DU DEBUG DE staff_take_attendance ---")
    print(f"Chemin du fichier views.py en cours d'exécution: {__file__}")
    print(f"Type de request.user: {type(request.user)}")
    print(f"Valeur de request.user: {request.user}")# ÉTAPE CLÉ : Récupérer l'instance Staffs liée à l'utilisateur CustomUser connecté
    # C'est ici que le Staffs.objects.get() DOIT se faire.
    try:
        current_staff_profile = Staffs.objects.get(admin=request.user)
        print(f"DEBUG: Profil Staffs récupéré: {current_staff_profile.admin.username}")
    except Staffs.DoesNotExist:
        print("DEBUG: ERREUR : Le profil Staffs n'a pas été trouvé pour cet utilisateur.")
        messages.error(request, "Votre profil de personnel n'a pas été trouvé ou n'est pas configuré correctement. Veuillez contacter l'administrateur.")
        return redirect('staff_home') 

    # Passer l'instance de l'OBJET Staffs (current_staff_profile) au formulaire via l'argument 'staff_instance'
    form = AttendanceForm(staff_instance=current_staff_profile) 
    
    if request.method == "POST":
        # Pour le POST, passez aussi l'instance du Staffs
        form = AttendanceForm(request.POST, staff_instance=current_staff_profile) # Passe l'OBJET Staffs complet
        if form.is_valid():
            subject_id = form.cleaned_data['subject_id']
            attendance_date = form.cleaned_data['attendance_date']
            session_year_id = form.cleaned_data['session_year_id']
            
            # Récupérer les objets de la base de données
            try:
                subject = Subjects.objects.get(id=subject_id)
                session_year = SessionYearModel.objects.get(id=session_year_id)
            except (Subjects.DoesNotExist, SessionYearModel.DoesNotExist):
                messages.error(request, "Matière ou année de session invalide.")
                return redirect('staff_take_attendance')

            # Vérifier si l'assiduité a déjà été marquée pour cette date et cette matière
            try:
                attendance_obj = Attendance.objects.get(subject_id=subject, attendance_date=attendance_date, session_year_id=session_year)
                messages.info(request, "L'assiduité pour cette matière et cette date a déjà été marquée. Vous pouvez la modifier.")
                students = Students.objects.filter(course_id=subject.course_id, session_year_id=session_year) 
            except Attendance.DoesNotExist:
                attendance_obj = Attendance.objects.create(subject_id=subject, attendance_date=attendance_date, session_year_id=session_year)
                messages.success(request, "Nouvelle entrée d'assiduité créée. Veuillez marquer la présence.")
                students = Students.objects.filter(course_id=subject.course_id, session_year_id=session_year) 
            
            # Préparer les formulaires individuels pour chaque étudiant
            student_forms = []
            for student in students:
                student_forms.append(MarkAttendanceForm(student_obj=student, attendance_id=attendance_obj))
            
            context = {
                'form': form, 
                'student_forms': student_forms,
                'attendance_obj_id': attendance_obj.id, 
                'subject_name': subject.subject_name,
                'attendance_date': attendance_date
            }
            return render(request, "staff_template/take_attendance_template.html", context)
        else:
            messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")

    context = {
        'form': form,
        'student_forms': [], 
    }
    return render(request, "staff_template/take_attendance_template.html", context)







@login_required
def staff_save_attendance(request):
    if request.method == "POST":
        attendance_obj_id = request.POST.get('attendance_obj_id')
        try:
            attendance_obj = Attendance.objects.get(id=attendance_obj_id)
        except Attendance.DoesNotExist:
            messages.error(request, "Erreur : Entrée d'assiduité introuvable.")
            return redirect('staff_take_attendance')

        # Les ID des étudiants et leur statut sont dans les POST data
        # Parcourir tous les étudiants et leurs statuts
        students = Students.objects.filter(course_id=attendance_obj.subject_id.course_id, session_year_id=attendance_obj.session_year_id)
        
        for student in students:
            student_id = student.id
            status_field_name = f'status_{student_id}' # Nom hypothétique du champ si vous construisiez des noms dynamiques
            status = request.POST.get(f'status_{student_id}') # L'ID de l'étudiant sera la clé dans POST
            
            # Pour le formulaire MarkAttendanceForm que nous avons défini, le champ est juste 'status' et 'student_id'
            # Nous devons itérer sur les données soumises
            
            # Une approche plus robuste est de recréer les formulaires et les valider
            form_data = {
                'status': 'on' if request.POST.get(f'status_{student.id}') else '', # 'on' si coché, vide sinon
                'student_id': student.id
            }
            mark_form = MarkAttendanceForm(form_data, student_obj=student, attendance_id=attendance_obj)
            
            if mark_form.is_valid():
                is_present = mark_form.cleaned_data['status']
                
                # Mettre à jour ou créer le rapport d'assiduité
                attendance_report, created = AttendanceReport.objects.update_or_create(
                    student_id=student,
                    attendance_id=attendance_obj,
                    defaults={'status': is_present}
                )
            else:
                messages.error(request, f"Erreur de validation pour l'étudiant {student.admin.last_name}: {mark_form.errors}")
                return redirect('staff_take_attendance') # Ou une page d'erreur plus spécifique
        
        messages.success(request, "Assiduité enregistrée avec succès.")
        return redirect('staff_take_attendance')
    
    messages.error(request, "Requête non valide.")
    return redirect('staff_take_attendance')


@login_required
def staff_view_attendance_report(request):
    form = AttendanceReportForm()
    attendance_data = None
    
    if request.method == "POST":
        form = AttendanceReportForm(request.POST)
        if form.is_valid():
            subject_id = form.cleaned_data['subject_id']
            session_year_id = form.cleaned_data['session_year_id']
            
            try:
                subject = Subjects.objects.get(id=subject_id)
                session_year = SessionYearModel.objects.get(id=session_year_id)
                
                # Récupérer toutes les dates d'assiduité pour la matière et la session
                all_attendance = Attendance.objects.filter(subject_id=subject, session_year_id=session_year).order_by('attendance_date')
                
                # Récupérer les étudiants inscrits à ce cours et session
                students = Students.objects.filter(course_id=subject.course_id, session_year_id=session_year).order_by('admin__last_name')
                
                attendance_data = []
                for student in students:
                    student_record = {
                        'student': student,
                        'attendance_status': [] # Liste des statuts (Présent/Absent) pour chaque date
                    }
                    for att_date_obj in all_attendance:
                        try:
                            report = AttendanceReport.objects.get(student_id=student, attendance_id=att_date_obj)
                            student_record['attendance_status'].append(report.status) # True pour présent, False pour absent
                        except AttendanceReport.DoesNotExist:
                            student_record['attendance_status'].append(None) # Indique qu'aucun rapport n'existe
                    attendance_data.append(student_record)
                
                context = {
                    'form': form,
                    'attendance_data': attendance_data,
                    'all_attendance_dates': [att.attendance_date for att in all_attendance], # Dates pour les en-têtes de colonne
                    'subject': subject,
                    'session_year': session_year,
                }
                return render(request, "staff_template/staff_view_attendance_report.html", context)

            except (Subjects.DoesNotExist, SessionYearModel.DoesNotExist):
                messages.error(request, "Matière ou année de session invalide.")
        else:
            messages.error(request, "Veuillez corriger les erreurs du formulaire.")
            
    context = {
        'form': form,
        'attendance_data': attendance_data,
    }
    return render(request, "staff_template/staff_view_attendance_report.html", context)


# ============================================================================================
# VUES POUR L'ÉTUDIANT
# ============================================================================================

@login_required
def student_view_attendance(request):
    student_obj = Students.objects.get(admin=request.user)
    
    # Récupérer toutes les assiduités pour les matières de cet étudiant et sa session
    # Il faut filtrer les matières par le cours de l'étudiant
    student_course = student_obj.course_id
    student_session_year = student_obj.session_year_id
    
    # Toutes les matières de son cours qui ont été marquées
    all_subjects_in_course = Subjects.objects.filter(course_id=student_course)
    
    attendance_records = []
    for subject in all_subjects_in_course:
        subject_attendances = Attendance.objects.filter(
            subject_id=subject,
            session_year_id=student_session_year
        ).order_by('attendance_date')
        
        for attendance_obj in subject_attendances:
            try:
                report = AttendanceReport.objects.get(student_id=student_obj, attendance_id=attendance_obj)
                attendance_records.append({
                    'subject_name': subject.subject_name,
                    'attendance_date': attendance_obj.attendance_date,
                    'status': "Présent" if report.status else "Absent"
                })
            except AttendanceReport.DoesNotExist:
                # Si pas de rapport pour cette date/matière, l'étudiant était probablement absent ou non marqué
                attendance_records.append({
                    'subject_name': subject.subject_name,
                    'attendance_date': attendance_obj.attendance_date,
                    'status': "Non marqué / Absent" # Ou toute autre indication
                })

    context = {
        'attendance_records': attendance_records
    }
    return render(request, "student_template/student_view_attendance.html", context)







@login_required
@user_passes_test(lambda user: user.user_type == "4")
def scolarite_home(request):
    # On récupère les données pour le dashboard
    from .models import Students, DemandeScolarite # Import local si nécessaire
    
    etudiants = Students.objects.all()
    demandes_nouvelles = DemandeScolarite.objects.filter(status='EN_ATTENTE').count()
    derniere_demandes = DemandeScolarite.objects.all().order_by('-created_at')[:10]

    context = {
        "page_title": "Tableau de Bord Scolarité",
        "total_students": etudiants.count(),
        "new_requests": demandes_nouvelles,
        "demandes": derniere_demandes,
        "etudiants": etudiants
    }
    return render(request, "scolarite_template/home_content.html", context)








@login_required
def manage_scolarite_demandes(request):
    if request.user.user_type != '4':
        return redirect('login')
        
    demandes = DemandeScolarite.objects.all().order_by('-created_at')
    context = {
        "demandes_all": demandes
    }
    return render(request, "scolarite_template/manage_document.html", context)

@login_required
def update_demande_status(request, demande_id, status):
    if request.user.user_type != '4':
        return redirect('login')
        
    demande = get_object_or_404(DemandeScolarite, id=demande_id)
    demande.status = status
    demande.save()
    messages.success(request, "Statut de la demande mis à jour avec succès !")
    return redirect('manage_scolarite_demandes')





'''''
def add_subject_save(request):
    if request.method != "POST":
        messages.error(request, "Méthode non autorisée pour cette action.")
        return redirect("add_subject")

    try:
        subject_name = request.POST.get("subject_name")
        course_id = request.POST.get("course")
        staff_id = request.POST.get("staff")

        # --- AJOUTE CES LIGNES POUR LE DÉBOGAGE ---
        print(f"DEBUG: subject_name from POST: '{subject_name}'")
        print(f"DEBUG: type of subject_name: {type(subject_name)}")
        # ----------------------------------------

        if not subject_name or not course_id or not staff_id:
            messages.error(request, "Tous les champs sont obligatoires.")
            return redirect("add_subject")

        # ... le reste de ton code (récupération des objets course_obj, staff_obj, création et sauvegarde du sujet)
        # ...
        course_obj = Courses.objects.get(id=course_id)
        staff_obj = Staffs.objects.get(id=staff_id)

        subject = Subjects(
            subject_name=subject_name,
            course_id=course_obj,
            staff_id=staff_obj,
        )
        subject.save()

        messages.success(request, "Matière ajoutée avec succès !")
        return redirect("add_subject")

    except Exception as e:
        messages.error(request, f"Échec de l'ajout de la matière : {str(e)}")
        return redirect("add_subject")

'''