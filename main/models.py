from django.db import models
from django.db.models import Sum
from django.db.models.functions import Coalesce
from django.utils import timezone


class Farm(models.Model):
    farm_no = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    location = models.CharField(max_length=255)
    inserted_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}"

    def feeds_used(self):
        total_feed = Log.objects.filter(lot__shed__farm=self).aggregate(
            total=Coalesce(Sum("feed"), 0)
        )["total"]
        return (total_feed or 0)

    def feeds_sold(self):
        total_feed = Feed.objects.filter(farm=self, sell=True).aggregate(
            total=Coalesce(Sum("unit"), 0)
        )["total"]
        return (total_feed or 0)

    def feeds_left(self):
        total_feed = Feed.objects.filter(farm=self).aggregate(
            total=Coalesce(Sum("unit"), 0)
        )["total"]
        return (total_feed or 0) - (self.feeds_used() or 0) - (self.feeds_sold() or 0)

class Shed(models.Model):
    shed_no = models.AutoField(primary_key=True)
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="sheds")
    shed_name = models.CharField(max_length=255)
    inserted_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.shed_name} ({self.farm.name})"


class Batch(models.Model):
    batch_no = models.AutoField(primary_key=True)
    batch_name = models.CharField(max_length=20, unique=True, blank=True)
    breed = models.CharField(max_length=255)
    unit = models.IntegerField()
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    active = models.BooleanField(default=True)
    remarks = models.TextField(blank=True)
    inserted_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-generate batch_name in the format YYB#
        if not self.batch_name:
            now = timezone.now()
            year_short = now.strftime("%y")
            # Count existing batches for this year to determine next sequence number
            count_for_year = Batch.objects.filter(inserted_date__year=now.year).count() + 1
            self.batch_name = f"{year_short}B{count_for_year}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.batch_name}"

    def units_after(self):
        lot_units = self.lots.aggregate(total=Sum("unit"))["total"]
        total_units = lot_units if lot_units is not None else self.unit
        total_mortality = Log.objects.filter(lot__batch=self).aggregate(
            total=Coalesce(Sum("mortality"), 0)
        )["total"]
        total_sale = Sale.objects.filter(lot__batch=self).aggregate(
            total=Coalesce(Sum("unit"), 0)
        )["total"]
        return (total_units or 0) - (total_mortality or 0) - (total_sale or 0)

    def units_mortality(self):
        total_mortality = Log.objects.filter(lot__batch=self).aggregate(
            total=Coalesce(Sum("mortality"), 0)
        )["total"]
        return (total_mortality or 0)

    def units_sold(self):
        total_sale = Sale.objects.filter(lot__batch=self).aggregate(
            total=Coalesce(Sum("unit"), 0)
        )["total"]
        return (total_sale or 0)

    def feeds_used(self):
        total_feed = Log.objects.filter(lot__batch=self).aggregate(
            total=Coalesce(Sum("feed"), 0)
        )["total"]
        return (total_feed or 0)


class Feed(models.Model):
    feed_no = models.AutoField(primary_key=True)
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="feeds")
    brand = models.CharField(max_length=255)
    unit = models.IntegerField()
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    sell = models.BooleanField(default=False)
    remarks = models.TextField(blank=True)
    inserted_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.brand} ({self.farm.name})"


class Lot(models.Model):
    lot_no = models.AutoField(primary_key=True)
    lot_name = models.CharField(max_length=255, blank=True, unique=True)
    batch = models.ForeignKey(Batch, on_delete=models.CASCADE, related_name="lots")
    shed = models.ForeignKey(Shed, on_delete=models.CASCADE, related_name="lots")
    unit = models.IntegerField()
    remarks = models.TextField(blank=True)
    inserted_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Auto-generate lot_name as farm name / shed name / batch name
        if not self.lot_name and self.shed_id and self.batch_id:
            farm_name = self.shed.farm.name
            shed_name = self.shed.shed_name
            batch_name = self.batch.batch_name
            self.lot_name = f"{farm_name}/{shed_name}/{batch_name}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.lot_name}"


class Log(models.Model):
    log_no = models.AutoField(primary_key=True)
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name="logs")
    mortality = models.IntegerField(null=True, blank=True)
    weight = models.DecimalField(max_digits=10, decimal_places=2,null=True, blank=True)
    feed = models.IntegerField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    log_date = models.DateField()
    inserted_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.log_no} - {self.lot.lot_name} ({self.log_date})"


class Sale(models.Model):
    sale_no = models.AutoField(primary_key=True)
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name="sales")
    unit = models.IntegerField()
    weight = models.DecimalField(max_digits=10, decimal_places=2)
    rate = models.DecimalField(max_digits=10, decimal_places=2)
    vendor = models.CharField(max_length=255)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    amount_received = models.DecimalField(max_digits=12, decimal_places=2)
    invoice_no = models.CharField(max_length=255, blank=True)
    remarks = models.TextField(blank=True)
    inserted_date = models.DateTimeField(auto_now_add=True)
    modified_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.sale_no} - {self.lot.lot_name}"
