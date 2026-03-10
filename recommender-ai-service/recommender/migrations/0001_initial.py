from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name='RecommendationLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True)),
                ('customer_id', models.IntegerField()),
                ('recommended_book_ids', models.JSONField(default=list)),
                ('strategy', models.CharField(default='top_rated', max_length=50)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'db_table': 'recommendation_logs', 'ordering': ['-created_at']},
        ),
    ]
