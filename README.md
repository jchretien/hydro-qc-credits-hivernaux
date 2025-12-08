# Hydro-Québec Peak Events - Home Assistant Integration

Intégration Home Assistant pour événements de pointe – Saison hivernale

This custom integration provides a Home Assistant sensor that monitors Hydro-Québec peak events for the winter season (credits hivernaux). The sensor displays the current state based on events from the Hydro-Québec API.

## Features

- Real-time monitoring of Hydro-Québec peak events
- Sensor states include:
  - **Normal**: No peak event currently active
  - **Regular Peak**: Regular peak period is active
  - **Regular Anchor**: Regular anchor period is active
  - **Critical Peak**: Critical peak period is active
  - **Critical Anchor**: Critical anchor period is active
  - **Pre-heat**: Pre-heating period is active
- Automatic updates every 5 minutes
- Event details available as sensor attributes

## Installation

### HACS (Recommended)

1. Add this repository as a custom repository in HACS
2. Search for "Hydro-Québec Peak Events" in HACS
3. Click Install
4. Restart Home Assistant

### Manual Installation

1. Copy the `custom_components/hydro_qc_peak_events` directory to your Home Assistant `custom_components` directory
2. Restart Home Assistant

## Configuration

Add the following to your `configuration.yaml` file:

```yaml
sensor:
  - platform: hydro_qc_peak_events
    name: "Hydro-Québec Peak Events"
```

### Configuration Variables

- **name** (Optional): Name of the sensor. Default: "Hydro-Québec Peak Events"

## Usage

After configuration, the sensor will appear in Home Assistant with the name you specified. The sensor state will show one of the following values:

- `Normal`
- `Regular Peak`
- `Regular Anchor`
- `Critical Peak`
- `Critical Anchor`
- `Pre-heat`

### Attributes

The sensor provides additional attributes:

- `total_events`: Number of events found for the current day
- `events`: List of up to 5 upcoming events with their type, start time, and end time

## Example Automations

### Adjust thermostat during peak events

```yaml
automation:
  - alias: "Reduce heating during peak events"
    trigger:
      - platform: state
        entity_id: sensor.hydro_quebec_peak_events
        to: "Critical Peak"
    action:
      - service: climate.set_temperature
        target:
          entity_id: climate.thermostat
        data:
          temperature: 18
```

### Notification for critical events

```yaml
automation:
  - alias: "Notify on critical peak event"
    trigger:
      - platform: state
        entity_id: sensor.hydro_quebec_peak_events
        to: "Critical Peak"
    action:
      - service: notify.mobile_app
        data:
          message: "Critical peak event started! Please reduce electricity consumption."
          title: "Hydro-Québec Alert"
```

## API Information

This integration uses the Hydro-Québec open data API:
- **API Endpoint**: https://donnees.hydroquebec.com/api/explore/v2.1/catalog/datasets/evenements-pointe/records
- **Offer Type**: CPC-D (Crédit Pointe Critique - Domestique)
- **Update Frequency**: Every 5 minutes

## Troubleshooting

Enable debug logging by adding the following to your `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.hydro_qc_peak_events: debug
```

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
