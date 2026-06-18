Python
import requests
import json

def send_slack_alert(indicator_name, value, threshold):
    """
    Envia alerta para o Slack via Webhook caso o indicador esteja abaixo da meta.
    """
    webhook_url = "https://hooks.slack.com/services/T000/B000/XXXX"
    
    if value < threshold:
        payload = {
            "text": f"🚨 *Alerta de Performance B2B* 🚨\nIndicator: {indicator_name}\nValue: {value}%\nGoal: {threshold}%\n*Ação Sugerida:* Revisar estoque no canal Farma."
        }
        response = requests.post(webhook_url, data=json.dumps(payload))
        return response.status_code
    return "Meta atingida"
