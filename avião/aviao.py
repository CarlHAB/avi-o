import requests
import math
import time
import sys  # Para encerrar o programa em caso de erro

def obter_coordenadas_destino(nome_local, api_key):
    url = "https://api.api-ninjas.com/v1/geocoding"
    headers = {"X-Api-Key": api_key}
    params = {"city": nome_local}
    resp = requests.get(url, headers=headers, params=params)

    if resp.status_code == 200 and resp.json():
        dados = resp.json()[0]
        latitude = dados.get("latitude")
        longitude = dados.get("longitude")
        return latitude, longitude
    else:
        print(f"Erro ao obter coordenadas para {nome_local}: {resp.status_code}")
        return None

class Aviao:
    def __init__(self, modelo, coode):
        self.modelo = modelo
        self.coode = coode
        self.tempo_decolagem = None  # em segundos
        self.velocidade_maxima = None  # em km/h

    def calcular_tempo_decolagem(self, massa, potencia):
        velocidade_de_decolagem = 280  
        velocidade_m_s = self.converter_para_m_s(velocidade_de_decolagem)
        self.tempo_decolagem = (massa * velocidade_m_s) / potencia
        return self.tempo_decolagem

    def converter_para_kmh(self, velocidade_m_s):
        return velocidade_m_s * 3.6

    def converter_para_m_s(self, velocidade_kmh):
        return velocidade_kmh / 3.6

class Modelo:
    operadores = {
        "Boeing 737": ["Gol Linhas Aéreas", "Azul", "American Airlines", "United Airlines", "Ryanair"],
        "Airbus A320": ["LATAM", "Azul", "EasyJet", "Lufthansa", "JetBlue"],
        "Embraer E190": ["Azul", "KLM Cityhopper", "Air Canada Express", "JetBlue", "Copa Airlines"],
        "Boeing 777": ["Emirates", "Qatar Airways", "United Airlines", "Air France", "Singapore Airlines"],
        "Airbus A330": ["TAP Air Portugal", "Delta Airlines", "Lufthansa", "Air France", "Qatar Airways"],
        "Boeing 787": ["LATAM", "British Airways", "American Airlines", "Qatar Airways", "ANA"],
        "Airbus A350": ["Qatar Airways", "Singapore Airlines", "Air France", "Iberia", "Lufthansa"]
    }

    dados_modelos = {
        "Boeing 737": {"velocidade_maxima": 946},
        "Airbus A320": {"velocidade_maxima": 871},
        "Embraer E190": {"velocidade_maxima": 829},
        "Boeing 777": {"velocidade_maxima": 905},
        "Airbus A330": {"velocidade_maxima": 875},
        "Boeing 787": {"velocidade_maxima": 913},
        "Airbus A350": {"velocidade_maxima": 945}
    }

    def __init__(self, fabricante, modelo, api_key):
        self.fabricante = fabricante
        self.modelo = modelo
        self.api_key = api_key
        self.dados = self.buscar_dados()

        if not self.dados:
            raise ValueError(f"Não encontrei {fabricante} {modelo} na API")

        try:
            self.nome = f"{self.dados.get('manufacturer', fabricante)} {self.dados.get('model', modelo)}"
            peso_lbs = self.dados.get('empty_weight_lbs')
            self.peso = float(peso_lbs) * 0.4536 if peso_lbs else 0
            comprimento_ft = self.dados.get('length_ft')
            self.comprimento = float(comprimento_ft) * 0.3048 if comprimento_ft else 0
            envergadura_ft = self.dados.get('wingspan_ft')
            self.envergadura = float(envergadura_ft) * 0.3048 if envergadura_ft else 0
            self.capacidade = self.dados.get('passengers') or None
            self.empresas = Modelo.operadores.get(self.nome, ["Desconhecido"])
        except Exception as e:
            self.nome = f"{fabricante} {modelo}"
            self.peso = 0
            self.comprimento = 0
            self.envergadura = 0
            self.capacidade = None
            self.empresas = ["Desconhecido"]

    def buscar_dados(self):
        url = "https://api.api-ninjas.com/v1/aircraft"
        headers = {"X-Api-Key": self.api_key}
        params = {"manufacturer": self.fabricante, "model": self.modelo}
        resp = requests.get(url, headers=headers, params=params)

        if resp.status_code == 200 and resp.json():
            return resp.json()[0]
        else:
            return None

    def __str__(self):
        empresas_str = ", ".join(self.empresas)
        capacidade_str = self.capacidade if self.capacidade is not None else "N/D"
        return (
            f"{self.nome}\n"
            f"Peso vazio: {self.peso:.0f} kg\n"
            f"Comprimento: {self.comprimento:.1f} m\n"
            f"Envergadura: {self.envergadura:.1f} m\n"
            f"Capacidade: {capacidade_str}\n"
            f"Empresas que usam: {empresas_str}"
        )

class coode:
    def __init__(self, latitude, longitude, api_key):
        self.latitude = latitude
        self.longitude = longitude
        self.api_key = api_key

    def calcular_rota_e_tempo(self, destino_local, aviao):
        coords_destino = obter_coordenadas_destino(destino_local, self.api_key)
        if not coords_destino:
            print(f"Não foi possível obter as coordenadas do destino: {destino_local}")
            return

        destino_latitude, destino_longitude = coords_destino

        delta_lat = destino_latitude - self.latitude
        delta_lon = destino_longitude - self.longitude
        distancia_graus = math.sqrt(delta_lat**2 + delta_lon**2)
        distancia_km = distancia_graus * 111  

        if aviao.velocidade_maxima is None or aviao.velocidade_maxima == 0:
            print("Velocidade máxima do avião não definida ou inválida.")
            return

        tempo_horas = distancia_km / aviao.velocidade_maxima
        horas = int(tempo_horas)
        minutos = int((tempo_horas - horas) * 60)

        print(f"Localização inicial: ({self.latitude:.4f}, {self.longitude:.4f})")
        print(f"Localização destino: ({destino_latitude:.4f}, {destino_longitude:.4f})")
        print(f"Distância aproximada: {distancia_km:.2f} km")
        print(f"Tempo estimado de viagem: {horas} horas e {minutos} minutos")

# --- Script principal ---

API_KEY = "Uwht5mpfAg6VHIZTI+/PHg==V0wAHwyUrcYjDgvJ"

print("Olá! Bem-vindo ao simulador de voo.")
time.sleep(1)
print("Vamos calcular a sua viagem.")
time.sleep(1)

modelos_disponiveis = list(Modelo.operadores.keys())
print("Escolha a empresa aérea pelo número correspondente:")
for i, modelo_nome in enumerate(modelos_disponiveis, start=1):
    print(f"{i}. {modelo_nome}")

while True:
    try:
        escolha = int(input("Digite o número da empresa aérea: "))
        if 1 <= escolha <= len(modelos_disponiveis):
            break
        else:
            print("Número inválido. Tente novamente.")
    except ValueError:
        print("Entrada inválida. Digite um número.")

nome_aviao_selecionado = modelos_disponiveis[escolha - 1]

origem = input("Qual o nome da cidade de origem? (Ex: São Paulo): ")
destino = input("Qual o nome da cidade de destino? (Ex: Paris): ")

print("\nÓtimo! Calculando rota e tempo de viagem...")
time.sleep(2)

coordenadas_origem = obter_coordenadas_destino(origem, API_KEY)

if coordenadas_origem:
    lat_origem, lon_origem = coordenadas_origem

    partes = nome_aviao_selecionado.split(" ", 1)
    fabricante = partes[0]
    modelo = partes[1] if len(partes) > 1 else ""

    try:
        modelo_aviao = Modelo(fabricante, modelo, API_KEY)
        local_origem = coode(lat_origem, lon_origem, API_KEY)
        meu_aviao = Aviao(modelo_aviao, local_origem)
        meu_aviao.velocidade_maxima = Modelo.dados_modelos[nome_aviao_selecionado]['velocidade_maxima']

    except ValueError as e:
        print(f"Erro: {e}")
        print("Não foi possível continuar a simulação. Encerrando o programa.")
        sys.exit(1)

    print("...")
    time.sleep(1)
    print("Conectando aos satélites...")
    time.sleep(2)
    print(f"Buscando informações do voo do {meu_aviao.modelo.nome}...")
    time.sleep(2)

    local_origem.calcular_rota_e_tempo(destino, meu_aviao)
else:
    print("\nNão foi possível obter as coordenadas da cidade de origem. Verifique o nome do local ou sua chave de API.")