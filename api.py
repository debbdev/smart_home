import requests

# TV Control APIs
class TVController:
    @staticmethod
    def samsung_control(ip, port, command, api_key=None):
        """Samsung SmartThings API or REST API"""
        try:
            # Samsung TV uses port 8001 for REST API
            url = f"http://{ip}:8001/api/v2/"
            
            commands = {
                'power': 'KEY_POWER',
                'volume_up': 'KEY_VOLUP',
                'volume_down': 'KEY_VOLDOWN',
                'mute': 'KEY_MUTE',
                'channel_up': 'KEY_CHUP',
                'channel_down': 'KEY_CHDOWN',
                'source': 'KEY_SOURCE'
            }
            
            if command in commands:
                response = requests.post(
                    url + f"keys/{commands[command]}",
                    timeout=5
                )
                return response.status_code == 200
            return False
        except Exception as e:
            print(f"Samsung control error: {e}")
            return False

    @staticmethod
    def lg_control(ip, port, command, api_key=None):
        """LG webOS TV API"""
        try:
            # LG webOS uses port 3000
            url = f"http://{ip}:3000/roap/api/command"
            
            commands_map = {
                'power': 1,
                'volume_up': 24,
                'volume_down': 25,
                'mute': 26,
                'channel_up': 27,
                'channel_down': 28
            }
            
            if command in commands_map:
                payload = {
                    'type': 'request',
                    'id': '1',
                    'uri': 'ssap://system/turnOff' if command == 'power' else f'ssap://audio/{command}'
                }
                response = requests.post(url, json=payload, timeout=5)
                return response.status_code == 200
            return False
        except Exception as e:
            print(f"LG control error: {e}")
            return False

    @staticmethod
    def sony_control(ip, port, command, api_key):
        """Sony Bravia API"""
        try:
            # Sony Bravia typically uses port 80
            url = f"http://{ip}/sony/IRCC"
            
            commands_map = {
                'power': 'AAAAAQAAAAEAAAAVAw==',
                'volume_up': 'AAAAAQAAAAEAAAASAw==',
                'volume_down': 'AAAAAQAAAAEAAAATAw==',
                'mute': 'AAAAAQAAAAEAAAAUAw==',
                'channel_up': 'AAAAAQAAAAEAAAAQAw==',
                'channel_down': 'AAAAAQAAAAEAAAARAw=='
            }
            
            if command in commands_map:
                headers = {
                    'X-Auth-PSK': api_key,
                    'Content-Type': 'text/xml'
                }
                soap_body = f'''<?xml version="1.0"?>
                <s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" 
                    s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">
                    <s:Body>
                        <u:X_SendIRCC xmlns:u="urn:schemas-sony-com:service:IRCC:1">
                            <IRCCCode>{commands_map[command]}</IRCCCode>
                        </u:X_SendIRCC>
                    </s:Body>
                </s:Envelope>'''
                
                response = requests.post(url, data=soap_body, headers=headers, timeout=5)
                return response.status_code == 200
            return False
        except Exception as e:
            print(f"Sony control error: {e}")
            return False

    @staticmethod
    def hisense_control(ip, port, command, api_key=None):
        """Hisense RemoteNOW API"""
        try:
            # Hisense uses MQTT or REST API on port 36669
            url = f"http://{ip}:36669/remote"
            
            commands_map = {
                'power': 'KEY_POWER',
                'volume_up': 'KEY_VOLUMEUP',
                'volume_down': 'KEY_VOLUMEDOWN',
                'mute': 'KEY_MUTE',
                'channel_up': 'KEY_CHANNELUP',
                'channel_down': 'KEY_CHANNELDOWN'
            }
            
            if command in commands_map:
                payload = {'keycode': commands_map[command]}
                response = requests.post(url, json=payload, timeout=5)
                return response.status_code == 200
            return False
        except Exception as e:
            print(f"Hisense control error: {e}")
            return False