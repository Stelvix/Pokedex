from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import TestCase
from selenium import webdriver
from selenium.webdriver.common.by import By

from equipes.models import Equipe


class PageEquipesFrontTest(TestCase):
    def test_la_page_affiche_le_formulaire(self):
        # Act : on ouvre la page des équipes
        response = self.client.get("/equipes/")

        # Assert : la page s'affiche avec le formulaire de création
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mes équipes")
        self.assertContains(response, "Créer l'équipe")

    def test_creer_une_equipe_depuis_la_page(self):
        # Act : on envoie le formulaire, comme si on cliquait sur le bouton
        response = self.client.post("/equipes/creer/", {"nom": "Team Rocket"}, follow=True)

        # Assert : le message de réussite s'affiche et l'équipe existe en base
        self.assertContains(response, "Team Rocket")
        self.assertContains(response, "a été créée")
        self.assertTrue(Equipe.objects.filter(nom="Team Rocket").exists())


class CreationEquipeSeleniumTest(StaticLiveServerTestCase):
    def setUp(self):
        # On ouvre Firefox (sans fenêtre) avant le test
        options = webdriver.FirefoxOptions()
        options.add_argument("--headless")
        self.navigateur = webdriver.Firefox(options=options)
        # Si un élément n'est pas encore là, on attend jusqu'à 5 secondes
        self.navigateur.implicitly_wait(5)

    def tearDown(self):
        # On ferme Firefox après le test
        self.navigateur.quit()

    def test_creer_une_equipe_dans_le_navigateur(self):
        # Arrange : on ouvre la page des équipes
        self.navigateur.get(self.live_server_url + "/equipes/")

        # Act : on tape un nom et on clique sur le bouton
        self.navigateur.find_element(By.NAME, "nom").send_keys("Team Rocket")
        self.navigateur.find_element(By.CLASS_NAME, "eq-btn").click()

        # Assert : le message de réussite s'affiche
        message = self.navigateur.find_element(By.CLASS_NAME, "alert-success")
        self.assertIn("Team Rocket", message.text)
        self.assertTrue(Equipe.objects.filter(nom="Team Rocket").exists())
