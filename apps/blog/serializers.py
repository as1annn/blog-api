from rest_framework import serializers
from .models import Category
from rest_framework import serializers
from  .models import Post
from apps.core.utils import format_localized_datetime

class CategorySerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ["id", "slug", "name"]

    def get_name(self, obj):
        request = self.context.get("request")
        lang = getattr(request, "LANGUAGE_CODE", "en") if request else "en"

        if lang == "ru":
            return obj.name_ru
        if lang == "kk":
            return obj.name_kk
        return obj.name_en

    from rest_framework import serializers
    from .models import Post
    from apps.core.utils import format_localized_datetime

    class PostSerializer(serializers.ModelSerializer):
        created_at_localized = serializers.SerializerMethodField()
        updated_at_localized = serializers.SerializerMethodField()

        class Meta:
            model = Post
            fields = [
                "id",
                "title",
                "slug",
                "content",
                "created_at",
                "updated_at",
                "created_at_localized",
                "updated_at_localized",
                "category",
            ]

        def get_created_at_localized(self, obj):
            return format_localized_datetime(obj.created_at)

        def get_updated_at_localized(self, obj):
            return format_localized_datetime(obj.updated_at)

        from rest_framework import serializers

        class BlogStatsSerializer(serializers.Serializer):
            blog = serializers.DictField()
            exchange_rates = serializers.DictField()
            current_time = serializers.CharField()