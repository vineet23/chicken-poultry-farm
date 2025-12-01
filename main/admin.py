from django.contrib import admin

from .models import Farm, Shed, Batch, Feed, Lot, Log, Sale

admin.site.site_header = "Chicken Farm Admin"
admin.site.site_title = "Chicken Farm Admin"
admin.site.index_title = "Chicken Farm Dashboard"


@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = (
        "farm_no",
        "name",
        "location",
        "feeds_left_display",
    )
    search_fields = ("name", "location")

    @admin.display(description="Feeds left")
    def feeds_left_display(self, obj):
        return obj.feeds_left()

@admin.register(Shed)
class ShedAdmin(admin.ModelAdmin):
    list_display = ("shed_no", "shed_name", "farm", "inserted_date", "modified_date")
    search_fields = ("shed_name", "farm__name")
    list_filter = ("farm",)


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = (
        "batch_no",
        "batch_name",
        "breed",
        "unit",
        "weight",
        "price",
        "active",
        "feeds_used_display",
        "units_mortality_display",
        "units_sold_display",
        "units_after_display",
    )
    search_fields = ("batch_name", "breed")
    list_filter = ("active",)

    @admin.display(description="Units left")
    def units_after_display(self, obj):
        return obj.units_after()

    @admin.display(description="Units mortality")
    def units_mortality_display(self, obj):
        return obj.units_mortality()

    @admin.display(description="Units sold")
    def units_sold_display(self, obj):
        return obj.units_sold()

    @admin.display(description="Feeds used")
    def feeds_used_display(self, obj):
        return obj.feeds_used()

@admin.register(Feed)
class FeedAdmin(admin.ModelAdmin):
    list_display = ("feed_no", "farm", "brand", "unit", "weight", "price", "sell")
    search_fields = ("brand", "farm__name")
    list_filter = ("farm", "sell")


@admin.register(Lot)
class LotAdmin(admin.ModelAdmin):
    list_display = ("lot_no", "lot_name", "batch", "shed", "unit")
    search_fields = ("lot_name", "batch__batch_name", "shed__shed_name")
    list_filter = ("batch", "shed")


@admin.register(Log)
class LogAdmin(admin.ModelAdmin):
    list_display = ("log_no", "lot", "log_date", "mortality", "weight", "feed")
    search_fields = ("lot__lot_name",)
    list_filter = ("log_date", "lot")


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        "sale_no",
        "lot",
        "unit",
        "weight",
        "rate",
        "vendor",
        "total_amount",
        "amount_received",
    )
    search_fields = ("lot__lot_name", "vendor", "invoice_no")
    list_filter = ("vendor",)
