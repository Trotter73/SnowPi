# SnowPi

Effects for the [Ryanteck SnowPi](https://thepihut.com/blogs/raspberry-pi-tutorials/ryanteck-snowpi-gpio-zero-guide), the
GPIO snowman for the Raspberry Pi: two blue eyes, an orange nose and six white body LEDs.

This program runs a shuffled show of 16 effects. A small web page lets you choose when the snowman is lit, how bright
he is, and which effects are in the shuffle. It starts at boot as a service and shuts down cleanly (LEDs off, GPIO pins
released) when it is stopped. It works the same way as the Christmas tree and star projects.

## Install

```bash
sudo apt install python3-gpiozero
git clone <this repository>
cd snowpi
python3 main.py
```

Your user needs to be in the `gpio` group (the default Raspberry Pi OS user is). Press Ctrl+C to stop.

## Running it

```bash
python3 main.py                   the full thing: schedule, shuffle and web page on port 8080
python3 main.py --effect rudolph  run one effect until you press Ctrl+C (no schedule, no web page)
python3 main.py --list            list the effects
python3 main.py --no-web          no web page (the schedule still applies)
python3 main.py --port 8000       use a different port
```

### The web page

Open `http://<the Pi's address>:8080/` from a phone or computer on your network. You can set:

* **When**: follow the active periods, always on, or always off.
* **Active periods**: up to four start and end times a day (for example 07:00 to 08:30 and 17:00 to 23:00). A period
  may run past midnight. Outside them the snowman is dark.
* **Brightness**, and an optional gentle dim over the last few minutes of each period.
* **Effects**: shuffle them, show just one, choose which ones are in the shuffle, and how long each one runs.
* **Skip to next effect**.

Changes apply immediately and are saved to `schedule.json`, so they survive a reboot. The page has no password, so only
use it on your home network and don't expose the port to the internet. `http://<address>:8080/api/status` shows the
current state as JSON.

## Starting at boot

Run the installer from the folder you cloned, as your normal user (it uses `sudo` itself):

```bash
./install-service.sh
```

It fills in your username and the folder path in `snowpi.service`, installs it as a systemd service and starts it, so it
also runs at every boot. Check on it with `systemctl status snowpi` or `journalctl -u snowpi -f`, restart it with
`sudo systemctl restart snowpi` and stop it with `sudo systemctl stop snowpi` (the LEDs go off and the pins are released).

If you already start it another way (a crontab `@reboot` line, `rc.local`, or a service you set up by hand), remove that
first so two copies don't fight over the pins. The installer stops with a message if it finds another service that runs
the same `main.py`.

### Flickering?

The LEDs are dimmed with software PWM, which can flicker slightly when the Pi is busy. If you see this, install and
start the pigpio daemon, then uncomment the `GPIOZERO_PIN_FACTORY=pigpio` line (and the two `pigpiod` lines) in
`snowpi.service`:

```bash
sudo apt install pigpio python3-pigpio
sudo systemctl enable --now pigpiod
```

Only do this if `pigpiod` is installed and running, otherwise the service won't start. pigpio is not available on the
Pi 5. gpiozero 2.x (Debian 13) and pigpio's software PWM work together, so no particular gpiozero version is needed.

## The effects

Run `python3 main.py --list` for the list with descriptions. They are `steady`, `walk_through`, `blink_eyes`,
`look_around`, `rudolph`, `snowfall`, `body_chase`, `twinkle`, `heartbeat`, `candle`, `breathe`, `alternate`, `ripple`,
`build_a_snowman`, `sparkle` and `morse_merry` (which flashes "MERRY CHRISTMAS" on his nose).

### Adding your own

Every effect is a function in `effects/`. It is given the snowman and a `stop` helper:

```python
import math
from snowpi.layout import BODY, EYES, NOSE

def my_effect(snowman, stop):
    """One line describing it (shown by --list)."""
    for t in stop.frames(30):                 # 30 times a second, until it is time to stop
        snowman.set_many(BODY, 0.5 + 0.5 * math.sin(t))
        snowman.set_many(EYES, 1)
        snowman.set(NOSE, 0.3)
```

Then add it to the list in `effects/__init__.py`. Use `stop.sleep(seconds)` instead of `time.sleep` (it returns `False`
when the effect should finish), and brightness values are from 0 to 1.

## The LEDs

| LED | GPIO pin |
| --- | --- |
| Nose | 25 |
| Left eye (his left) | 23 |
| Right eye (his right) | 24 |
| Body, six LEDs | 7, 8, 9, 17, 18, 22 |

These come from the SnowPi demo pages on The Pi Hut. Effects that run "down" the body use the order in `snowpi/layout.py`
(`BODY`), which assumes the body LEDs are listed from top to bottom. The documentation doesn't say, so check once:

```bash
python3 identify.py --order    nose, left eye, right eye, then the body LEDs one at a time
python3 identify.py --body     just the body LEDs, in the order the program thinks is top to bottom
python3 identify.py --eyes     the two eyes alternately
python3 identify.py --pins     the table of LEDs and GPIO pins
python3 identify.py --all
```

If `--body` doesn't light them from the top of the snowman down to the bottom, change the `BODY` list in
`snowpi/layout.py` to the right order (for example `BODY = [3, 5, 4, 6, 8, 7]`; positions 3 to 8 are the pins 7, 8, 9,
17, 18, 22 in that order). Nothing else needs to change.

GPIO 7, 8 and 9 are also the SPI pins, so don't enable SPI in `raspi-config` while the SnowPi is fitted.

## Files

| Path | What it is |
| --- | --- |
| `main.py` | the program |
| `identify.py` | LED check |
| `effects/` | the effects |
| `snowpi/` | driver, layout, schedule, web page and the loop that runs the effects |
| `snowpi.service` | systemd service |
| `install-service.sh` | installs and starts the service |

## Credits

The SnowPi is made by Ryanteck. The pin numbers come from the SnowPi guide and demos on The Pi Hut, including the demo
programs by Tony Goodhew and Jarle Tiegland, which inspired some of the effects. The framework (schedule, web page and
clean exit) is shared with the Christmas tree and star projects.
