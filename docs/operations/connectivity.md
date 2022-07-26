# Jetson connectivity and development access

Our Jetson devices primarily live on robots. To interact with them, you need terminal access.
Ideally, you also want the Jetson to have Internet access.

In our lab and similar environments, you can ensure and assume Internet access. In competition, it
is unlikely (and usually against competition rules) to give the robot access to the Internet.

## Available connection types

The options for connecting are as follows.

### UW Wi-Fi (Recommended)

If the Jetson has a Wi-Fi dongle attached, you can have it connect to Wi-Fi on boot. Our default
device setups should already do this. Note that once this is set up, the device _remembers_ which
dongle was used; if you swap to a different Wi-Fi antenna, you must remove and re-add the Wi-Fi
network.

See [](#identifying-the-ip-address-or-hostname-of-a-jetson) to learn how to identify the IP address
of the Jetson.

If the connection doesn't work, it is likely that the Jetson either isn't on or isn't connected to
Wi-Fi (or the Internet). If this is the case, you'll need to connect using one of the other options
and investigate. See below on how to connect to Wi-Fi if you need to reconnect it.

#### Connecting to UW Wi-Fi

These steps _should_ already be done for every Jetson on initial setup. However, if there's an
issue, it can be redone.

If connecting to UW Wi-Fi, register the Wi-Fi adapter's MAC address (often printed on it with a
sticker, or can be checked with `ifconfig`) with UW IT [here](https://cppm-uwtc-01.infra.washington.edu/guest/mac_create.php)
. You should log in with the `robomstr@uw.edu` account **in a private tab**; ask a lead to log in
for you if you don't know the credentials.

Once enrolled, you can connect to Wi-Fi with the following command:

```
sudo nmcli dev wifi connect "University of Washington"
```

### RMTestField Wi-Fi

If in a place without effective Internet-enabled Wi-Fi, you can use the RMTestField network as a
backup. _This is not recommended_, since a) the Jetson may auto-connect this network in the future
instead of UW Wi-Fi and b) it does not provide Internet access.

Nonetheless, it _is_ an option. The steps are the same as for an Ethernet connection: identify the
device's IP address via another wired option or use its hostname directly.

### USB C (Good fallback)

Most other options described on this page involve an intermediary (Wi-Fi network, Ethernet router,
or similar) to communicate. The USB-C option does not require _any_ devices other than your host PC,
a Jetson, and a USB-C cable.

To use this option, plug one end of a USB cable into your host PC (e.g. laptop) and the other into
the "recovery port" of the Jetson. _This is a specific port, and it only works with this port._ The
appropriate port is the one next to the white "on" LED, on the same side as the GPIO pin bank.

Once wired in, you should have a dedicated network connection between the two devices. The Jetson's
IP address is always `192.168.55.1` on this network. You can also use the hostname as usual.

### Ethernet cable

You can plug the Jetson into Ethernet. It should appear in fleet-status if this network has Internet
access. You can also use the hostname or wire in directly to get its IP address.

### Micro-USB serial console (Last resort)

If other options don't work (which sometimes happens if the Jetson's operating system is
misbehaving), the simplest option is to use the serial client port.

The serial port is the Micro USB port on the same face, but opposite end, as the Type-C USB recovery
port described above.

Connect a Micro USB cable between that port and your computer. Download a COM port/serial port/tty
terminal. On Windows, [PuTTY](https://www.chiark.greenend.org.uk/~sgtatham/putty/) is a great
choice. On Linux, `minicom` or `screen` works well. On macOS, `screen` should work.

Identify the serial port name that the device has been registered as and connect to it. Use baud
rate 115200. See [here](https://developer.ridgerun.com/wiki/index.php?title=Xavier/In_Board/Getting_in_Board/Serial_Console)
for a more detailed walkthrough targeting Linux.

## Giving the Jetson Internet access

To be able to pull new code, install packages, or push changes from the device, you _likely_ need to
connect the Jetson to a network. USB cables to a laptop _do not_ do this. The options are:

- Connect the Jetson to an Ethernet cable. This should "just work". It is fast and reliable.
  Unfortunately, Ethernet cables limit your ability to drive the robot. Also note that the ARUW lab
  has an undiagnosed quirk involving Ethernet connectivity -- connections may fail or time out for
  unspecified reasons. To fix this, disable IPv6. You can run `~/dev_startup.sh` to disable it.
- Connect the Jetson to Wi-Fi. We have a handful of varieties of USB Wi-Fi dongles which work for
  this purpose. If the Jetson was set up following the standard `jetson-setup` instructions, it will
  automatically attempt to connect to Wi-Fi via the dongle it was initially set up with. If you
  change dongles, you might need to use `nmcli` to delete and re-configure the connection.

Note that an Internet connection is _not_ required for system operation, only for debugging.



## Identifying the IP address or hostname of a Jetson

To connect to a Jetson via Wi-Fi or Ethernet, you need to know its IP address or hostname.

The IP address should work in any situation when you're on the same extended network: Wi-Fi and
Ethernet are the prime examples. This includes anywhere on UW campus, even via the VPN from home.
The hostname is easier to remember but only works when you're on the same LAN -- USB-C wire,
Ethernet in the same room, the RMTestField network or a "hotspot".

The easiest way to identify the IP address of a Jetson, assuming it has Internet access, is to check
[the fleet-status wiki](https://gitlab.com/aruw/fleet-status/-/wikis/home). Find the Jetson that
you're trying to connect to, and identify the IPV4 address for the Wi-Fi network (generally under
the `wlan0` section). Note that fleet-status takes up to five minutes to update.

Alternately, you will need to connect via a wired method and/or hostname, and then run `ifconfig`
manually to identify the IP address it has been assigned.

If you are in a scenario where the hostname is acceptable, you can directly use the string
`jetson-aruw-LETTER.local`, where `LETTER` is the Greek letter assigned to it as a name. For
example, `jetson-aruw-lambda.local`.

Finally, if you are connected via USB-C directly to the host port, the IP address is always
`192.168.55.1`.

Once you have its IP address or hostname, SSH like this:

```
ssh aruw@1.2.3.4
# or:
ssh aruw@jetson-aruw-lambda.local
```

Substituting the real IP address or letter.

This will give you a remote terminal in which you can run other commands.
