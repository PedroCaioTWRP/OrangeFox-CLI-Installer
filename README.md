# OrangeFox CLI Mobile

<p align="center">
  <img src="assets/logo.svg" width="700" alt="OrangeFox CLI logo">
</p>

<p align="center">
  <b>Android Mobile Diagnostic Toolkit</b><br>
  Diagnóstico, análise e monitoramento diretamente pelo Termux.
</p>

## Sobre

OrangeFox CLI é uma ferramenta de diagnóstico Android executada pelo terminal do celular.

## Recursos

- Informações do dispositivo Android
- Monitoramento USB e OTG
- Verificação de adaptadores Wi-Fi USB
- Estado do Bluetooth
- Detecção ADB e Fastboot
- Informações de CPU, RAM e armazenamento
- Bateria e temperatura
- Rede e conectividade
- Diagnóstico SELinux e Verified Boot
- Inspeção de partições e montagens
- Análise de arquivos ZIP e IMG
- Cálculo SHA-256
- Exportação de relatório JSON

## Requisitos

- Android
- Termux
- Python 3
- Rich
- Ferramentas ADB/Fastboot opcionais

## Instalação

```bash
git clone https://github.com/PedroCaioTWRP/OrangeFox-CLI.git
cd OrangeFox-CLI
python -m pip install -r requirements.txt
python orangefox.py
```

## Versão

1.1.0

## Criador

**PedroCaioTWRP**

## Aviso

As funções são destinadas principalmente a diagnóstico e consulta.
A disponibilidade dos dados depende das permissões e recursos do Android.
