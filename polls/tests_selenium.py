from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium.webdriver.firefox.webdriver import WebDriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from django.contrib.auth.models import User
import time

class MySeleniumTests(StaticLiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        opts = Options()
        opts.add_argument("--headless")  # Crucial para Isard y GitHub Actions
        cls.selenium = WebDriver(options=opts)
        cls.selenium.implicitly_wait(10)
        
        # Crear superusuario si no existe
        if not User.objects.filter(username="isard").exists():
            User.objects.create_superuser("isard", "isard@isardvdi.com", "pirineus")

    @classmethod
    def tearDownClass(cls):
        cls.selenium.quit()
        super().tearDownClass()

    def test_crear_grup_i_verificar_en_usuari(self):
        nom_grup = "CIB_M03_EAC2"
        wait = WebDriverWait(self.selenium, 20) # Espera de hasta 20 segundos
        
        # 1. Login en el admin
        self.selenium.get(f'{self.live_server_url}/admin/login/')
        wait.until(EC.presence_of_element_located((By.NAME, "username"))).send_keys("isard")
        self.selenium.find_element(By.NAME, "password").send_keys("pirineus")
        self.selenium.find_element(By.XPATH, '//input[@type="submit"]').click()

        # 2. Ir a crear el Grupo
        self.selenium.get(f'{self.live_server_url}/admin/auth/group/add/')
        wait.until(EC.presence_of_element_located((By.ID, "id_name"))).send_keys(nom_grup)
        self.selenium.find_element(By.NAME, "_save").click()

        # 3. Verificar que el grupo aparece en la lista (Confirmación visual)
        wait.until(EC.presence_of_element_located((By.ID, "result_list")))
        assert nom_grup in self.selenium.page_source, f"El grupo {nom_grup} no se guardó correctamente."

        # 4. Ir a crear un Usuario (Paso 1)
        self.selenium.get(f'{self.live_server_url}/admin/auth/user/add/')
        wait.until(EC.presence_of_element_located((By.ID, "id_username"))).send_keys("test_user_final")
        self.selenium.find_element(By.ID, "id_password1").send_keys("Pass12345!")
        self.selenium.find_element(By.ID, "id_password2").send_keys("Pass12345!")
        self.selenium.find_element(By.NAME, "_save").click()

        # 5. PASO DEFINITIVO: Comprobar el grupo en la ficha del usuario
        # Esperamos a que cargue cualquier elemento del formulario de edición (ej. el fieldset)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "aligned")))
        
        # Buscamos el nombre del grupo en el texto visible de toda la página. 
        # Esto evita errores si el ID del select es 'id_groups' o 'id_groups_from'
        contenido_visible = self.selenium.find_element(By.TAG_NAME, "body").text
        
        assert nom_grup in contenido_visible, f"ERROR: El grupo '{nom_grup}' no aparece en las opciones del usuario."
        
        print(f"\n>>> ÉXITO: Grupo '{nom_grup}' detectado correctamente en la interfaz.")
