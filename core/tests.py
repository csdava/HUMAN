"""核心模型、工具函数与关键接口的基础回归测试。

运行：python manage.py test core
"""
from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Child, FoodMaterial
from .nutrition import recommend_intake_for_age
from .recipe_nutrition_estimate import estimate_from_ingredients_text


class ChildModelTests(TestCase):
    def setUp(self):
        self.child = Child.objects.create(name='测试儿童', nickname='测测', gender='M')

    def test_generate_bind_code_is_six_chars_and_unique(self):
        code = self.child.generate_bind_code()
        self.assertEqual(len(code), 6)
        self.assertEqual(self.child.bind_code, code)

    def test_add_power_levels_up(self):
        upgraded = self.child.add_power(40)
        self.assertTrue(upgraded)
        self.assertEqual(self.child.level, 2)
        self.assertEqual(self.child.power, 0)
        self.assertEqual(self.child.power_to_next, 80)

    def test_check_gem_color_and_five_color_complete(self):
        for category in ('grain', 'protein', 'vegetable', 'fruit', 'dairy'):
            self.child.check_gem_color(category)
        self.assertTrue(self.child.is_five_color_complete())

    def test_age_years_returns_none_without_birth_date(self):
        self.assertIsNone(self.child.age_years())
        self.child.birth_date = date(2018, 1, 1)
        self.child.save()
        self.assertIsInstance(self.child.age_years(), int)


class NutritionHelperTests(TestCase):
    def test_recommend_intake_for_age(self):
        self.assertIsNone(recommend_intake_for_age(None))
        rec = recommend_intake_for_age(8)
        self.assertIsNotNone(rec)
        self.assertLess(rec.calories_kcal_min, rec.calories_kcal_max)
        self.assertLess(rec.protein_g_min, rec.protein_g_max)

    def test_estimate_from_ingredients_text(self):
        FoodMaterial.objects.create(
            name='番茄', category='vegetable', color='green',
            protein=0.9, carbohydrate=3.9, fat=0.2, calories=19,
        )
        result = estimate_from_ingredients_text('番茄 100g')
        self.assertIn('lines', result)
        self.assertGreater(result.get('calories', 0), 0)


class AuthAndSecurityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='child_user', password='pw123456')
        Child.objects.create(name='小明', nickname='明明', gender='M', user=self.user)

    def test_child_pages_require_login(self):
        for url in ('/child/health/', '/child/meal-history/'):
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302)
            self.assertIn('/login/', resp['Location'])

    def test_admin_setup_blocked_when_superuser_exists(self):
        User.objects.create_superuser(username='boss', password='pw123456', email='b@e.com')
        resp = self.client.post('/setup/', {'admin_username': 'hacker', 'admin_password': 'x'})
        self.assertEqual(resp.status_code, 403)
        self.assertFalse(User.objects.filter(username='hacker').exists())

    def test_login_redirects_child_to_dashboard(self):
        resp = self.client.post(
            '/login/',
            {'username': 'child_user', 'password': 'pw123456', 'role': 'child'},
        )
        self.assertRedirects(resp, reverse('child_dashboard'))


class ParentBindFlowTests(TestCase):
    def setUp(self):
        self.child_user = User.objects.create_user(username='kid', password='pw123456')
        self.child = Child.objects.create(name='小红', nickname='红红', gender='F', user=self.child_user)
        self.code = self.child.generate_bind_code()
        User.objects.create_user(username='mom', password='pw123456')

    def test_bind_child_success_and_reject_rebind(self):
        self.client.login(username='mom', password='pw123456')
        resp = self.client.post('/parent/bind-child/', {'bind_code': self.code})
        self.assertTrue(resp.json()['success'])
        self.child.refresh_from_db()
        self.assertEqual(self.child.parent.username, 'mom')

        User.objects.create_user(username='dad', password='pw123456')
        self.client.login(username='dad', password='pw123456')
        resp = self.client.post('/parent/bind-child/', {'bind_code': self.code})
        self.assertFalse(resp.json()['success'])
