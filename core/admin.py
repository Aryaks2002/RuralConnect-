from django.contrib import admin
from django.utils.html import format_html
from .models import Complaint, Project, Event, Volunteer, Feedback, Review

# Safely unregister the Site model
try:
    from django.contrib.sites.models import Site
    admin.site.unregister(Site)
except Exception:
    pass

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    # ... rest of your existing code ...

    # ...existing code...

    list_display = ('id', 'name', 'category', 'status_badge', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('name', 'category', 'description')
    readonly_fields = ('created_at',)
    
    def status_badge(self, obj):
        colors = {
            'Pending': 'bg-yellow-100 text-yellow-800',
            'In Review': 'bg-blue-100 text-blue-800',
            'Resolved': 'bg-green-100 text-green-800',
            'Rejected': 'bg-red-100 text-red-800'
        }
        return format_html(
            '<span class="px-2 py-1 text-sm rounded-full {}">{}</span>',
            colors.get(obj.status, ''),
            obj.status
        )
    status_badge.short_description = 'Status'

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'start_date', 'end_date')
    list_filter = ('status',)
    search_fields = ('title', 'category')
    date_hierarchy = 'start_date'

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    # What columns to show in the list view
    list_display = ('title', 'event_type_display', 'date_time_display', 'location', 'urgent_status', 'active_status')
    
    # Enable direct editing of these fields in the list view
    list_editable = ('location', )
    
    # Add filters in the right sidebar
    list_filter = (
        ('event_type', admin.ChoicesFieldListFilter),
        ('is_urgent', admin.BooleanFieldListFilter),
        ('is_active', admin.BooleanFieldListFilter),
        ('date', admin.DateFieldListFilter),
    )
    
    # Add search functionality
    search_fields = ('title', 'location', 'description')
    
    # Default ordering
    ordering = ('-date', 'time')
    
    # Add date-based drilldown navigation
    date_hierarchy = 'date'
    
    # Fields grouping in the edit form
    fieldsets = (
        ('Event Information', {
            'fields': ('title', 'event_type', 'description', 'location')
        }),
        ('Date and Time', {
            'fields': ('date', 'time'),
        }),
        ('Status', {
            'fields': ('is_urgent', 'is_active'),
            'classes': ('wide',),
            'description': 'Control the visibility and urgency of the event.'
        }),
    )
    
    # Custom column display methods
    def event_type_display(self, obj):
        icons = {
            'meeting': '📢 Meeting',
            'health': '🩺 Health',
            'education': '📚 Education',
            'emergency': '⚠️ Emergency'
        }
        return format_html('<span style="font-weight: 500;">{}</span>', 
                         icons.get(obj.event_type, obj.get_event_type_display()))
    event_type_display.short_description = 'Type'

    def date_time_display(self, obj):
        return format_html('{} <br/> <span style="color: #666;">{}</span>', 
                         obj.date.strftime('%b %d, %Y'), 
                         obj.time.strftime('%I:%M %p'))
    date_time_display.short_description = 'Date & Time'

    def urgent_status(self, obj):
        if obj.is_urgent:
            return format_html('<span style="color: #ef4444;">⚠️ Urgent</span>')
        return format_html('<span style="color: #666;">Regular</span>')
    urgent_status.short_description = 'Priority'

    def active_status(self, obj):
        if obj.is_active:
            return format_html('<span style="color: #22c55e;">● Active</span>')
        return format_html('<span style="color: #666;">● Inactive</span>')
    active_status.short_description = 'Status'

    # Custom actions
    actions = ['make_urgent', 'make_regular', 'activate_events', 'deactivate_events']

    def make_urgent(self, request, queryset):
        queryset.update(is_urgent=True)
    make_urgent.short_description = "Mark selected events as urgent"

    def make_regular(self, request, queryset):
        queryset.update(is_urgent=False)
    make_regular.short_description = "Mark selected events as regular"

    def activate_events(self, request, queryset):
        queryset.update(is_active=True)
    activate_events.short_description = "Activate selected events"

    def deactivate_events(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_events.short_description = "Deactivate selected events"

    class Media:
        css = {
            'all': ('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap',)
        }

@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ('name', 'contact', 'skills', 'registered_at')
    list_filter = ('skills',)
    search_fields = ('name', 'contact')

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'get_user_display', 'message_preview', 'rating_display', 'created_at')
    list_filter = (
        ('created_at', admin.DateFieldListFilter),
        'rating',
        'is_feedback',
    )
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'name', 'message')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    list_per_page = 20
    ordering = ('-created_at',)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

    def get_user_display(self, obj):
        if obj.user:
            return format_html(
                '<a href="{}">{}</a>',
                f'../auth/user/{obj.user.id}/change/',
                obj.user.get_full_name() or obj.user.username
            )
        return obj.name or 'Anonymous'
    get_user_display.short_description = 'User'
    get_user_display.admin_order_field = 'user__username'

    def rating_display(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #FFD700;">{}</span> ({})',
            stars,
            obj.rating
        )
    rating_display.short_description = 'Rating'
    rating_display.admin_order_field = 'rating'

    def message_preview(self, obj):
        if not obj.message:
            return '-'
        preview = obj.message[:100]
        if len(obj.message) > 100:
            preview += '...'
        return format_html('<span title="{}">{}</span>', obj.message, preview)
    message_preview.short_description = 'Message'

    # Custom actions
    actions = ['mark_as_feedback', 'mark_as_review']

    def mark_as_feedback(self, request, queryset):
        updated = queryset.update(is_feedback=True)
        self.message_user(request, f'{updated} items marked as feedback.')
    mark_as_feedback.short_description = "Mark selected items as feedback"

    def mark_as_review(self, request, queryset):
        updated = queryset.update(is_feedback=False)
        self.message_user(request, f'{updated} items marked as reviews.')
    mark_as_review.short_description = "Mark selected items as reviews"

    class Media:
        css = {
            'all': (
                'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap',
            )
        }

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('name', 'rating_display', 'review_preview', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('name', 'review_text')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    def rating_display(self, obj):
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: #FFD700;">{}</span> ({})',
            stars,
            obj.rating
        )
    rating_display.short_description = 'Rating'
    rating_display.admin_order_field = 'rating'

    def review_preview(self, obj):
        if not obj.review_text:
            return '-'
        preview = obj.review_text[:100]
        if len(obj.review_text) > 100:
            preview += '...'
        return format_html('<span title="{}">{}</span>', obj.review_text, preview)
    review_preview.short_description = 'Review'

    class Media:
        css = {
            'all': ('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap',)
        }
