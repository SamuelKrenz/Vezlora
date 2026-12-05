from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('loja', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='produto',
            name='tamanho',
            field=models.CharField(default='Único', max_length=50),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='produto',
            name='cor',
            field=models.CharField(default='Variada', max_length=50),
            preserve_default=False,
        ),
    ]
