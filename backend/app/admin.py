from django.contrib import admin

from .models import DemoDataset


@admin.register(DemoDataset)
class DemoDatasetAdmin(admin.ModelAdmin):
    list_display = ('title', 'row_count', 'updated_at')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at', 'updated_at', 'row_count')

    @admin.display(description='Строк')
    def row_count(self, obj):
        return len(obj.data) if isinstance(obj.data, list) else 0
