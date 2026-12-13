def calcular_resistor(v_fonte, v_led, i_ma):
    """
    Calcula o valor do resistor e a potência dissipada usando a Lei de Ohm.
    
    Parâmetros:
    v_fonte (float): Tensão da fonte em volts
    v_led (float): Tensão do LED em volts
    i_ma (float): Corrente em miliamperes
    
    Retorna:
    tuple: (resistencia_em_ohms, potencia_em_watts)
    """
    tensao_across = v_fonte - v_led
    corrente_em_amps = i_ma / 1000
    
    resistencia_em_ohms = tensao_across / corrente_em_amps
    potencia_em_watts = tensao_across * corrente_em_amps
    
    return resistencia_em_ohms, potencia_em_watts


if __name__ == '__main__':
    try:
        v_fonte = float(input("Digite a tensão da fonte (em volts): "))
        v_led = float(input("Digite a tensão do LED (em volts): "))
        i_ma = float(input("Digite a corrente (em mA): "))
        
        resistencia, potencia = calcular_resistor(v_fonte, v_led, i_ma)
        print(f"\nResistor necessário: {resistencia:.2f} Ω")
        print(f"Potência dissipada: {potencia:.4f} W")
    except ValueError:
        print("Por favor, insira valores numéricos válidos.")
