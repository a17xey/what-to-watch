import os
import unittest

os.environ['DATABASE_URL'] = 'sqlite:///:memory:'

from opinions_app import Opinion, app, db


class OpinionTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app.test_client()
        self.context = app.app_context()
        self.context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def test_empty_index(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Пока нет мнений'.encode(), response.data)

    def test_create_and_view(self):
        response = self.client.post('/create/', data={
            'title': 'Луна', 'text': 'Спокойная фантастика.',
            'source': 'https://example.com/film',
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        opinion = db.session.execute(db.select(Opinion)).scalar_one()
        self.assertEqual(opinion.title, 'Луна')
        self.assertIn('Спокойная фантастика.'.encode(), self.client.get('/').data)
        self.assertEqual(self.client.get('/opinion/99999').status_code, 404)

    def test_duplicate_and_invalid_form(self):
        data = {'title': 'Луна', 'text': 'Хороший фильм.'}
        self.client.post('/create/', data=data)
        response = self.client.post('/create/', data=data)
        self.assertIn('Такое мнение уже существует.'.encode(), response.data)
        self.assertEqual(db.session.query(Opinion).count(), 1)
        self.client.post('/create/', data={'title': '', 'text': ''})
        self.assertEqual(db.session.query(Opinion).count(), 1)


if __name__ == '__main__':
    unittest.main()
