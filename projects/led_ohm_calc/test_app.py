import unittest
import app_main


class TestCalcularResistor(unittest.TestCase):
    def test_calculo_basico(self):
        # Caso: 5V fonte, 2V LED, 10mA corrente
        resistencia, potencia = app_main.calcular_resistor(5.0, 2.0, 10.0)
        self.assertAlmostEqual(resistencia, 300.0, places=2)
        self.assertAlmostEqual(potencia, 0.03, places=2)
    
    def test_calculo_com_decimais(self):
        # Caso: 3.3V fonte, 1.8V LED, 5mA corrente
        resistencia, potencia = app_main.calcular_resistor(3.3, 1.8, 5.0)
        self.assertAlmostEqual(resistencia, 300.0, places=2)
        self.assertAlmostEqual(potencia, 0.0075, places=4)
    
    def test_valores_altos(self):
        # Caso: 12V fonte, 2V LED, 20mA corrente
        resistencia, potencia = app_main.calcular_resistor(12.0, 2.0, 20.0)
        self.assertAlmostEqual(resistencia, 500.0, places=2)
        self.assertAlmostEqual(potencia, 0.2, places=1)


if __name__ == '__main__':
    unittest.main()
