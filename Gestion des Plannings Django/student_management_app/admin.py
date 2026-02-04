from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, AdminHOD, Staffs, Courses, Subjects, Students, Attendance, AttendanceReport, LeaveReportStudent, LeaveReportStaff, FeedBackStudent, FeedBackStaffs

# Register your models here.
class UserModel(UserAdmin):
    pass

from .models import Planning

@admin.register(Planning)
class PlanningAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'day', 'time_slot', 'date', 'course_id')
    list_filter = ('day', 'time_slot', 'course_id')
    search_fields = ('subject', 'title')
    ordering = ('day', 'time_slot')


admin.site.register(CustomUser, UserModel)

admin.site.register(AdminHOD)
admin.site.register(Staffs)
admin.site.register(Courses)
admin.site.register(Subjects)
admin.site.register(Students)
admin.site.register(Attendance)
admin.site.register(AttendanceReport)
admin.site.register(LeaveReportStudent)
admin.site.register(LeaveReportStaff)
admin.site.register(FeedBackStudent)
admin.site.register(FeedBackStaffs)
#admin.site.register(NotificationStudent)
#admin.site.register(NotificationStaffs)
