# How to update Pyscript for Home-Assistant

## Github Repository
- https://github.com/custom-components/pyscript 

## In Home-Assistant open a Terminal

Example for realase v3.0.0 
```bash
cd /config/custom_components/pyscript
wget https://github.com/custom-components/pyscript/releases/download/3.0.0/hass-custom-pyscript.zip
unzip -o hass-custom-pyscript.zip
rm hass-custom-pyscript.zip
```

You can run Pyscript’s test suite on a PC without a running Home Assistant installation.  
The tests use Home Assistant’s Python test fixtures.

```bash
git clone https://github.com/custom-components/pyscript.git
cd pyscript
python3.14 -m venv venv
source venv/bin/activate
pip install -r tests/requirements_test.txt
pytest
```
