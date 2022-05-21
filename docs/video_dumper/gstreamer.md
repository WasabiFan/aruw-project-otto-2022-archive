# GStreamer

A digest of the GStreamer documentation, what should be in the GStreamer documentation, and helpful links.

## Setting up GStreamer

Install GStreamer with

`sudo apt-get install python-gst-1.0`

Install PyGObject for Python bindings

`pip install PyGObject`

Plugins (i.e., all the codecs and elements), can be installed with variations of

`sudo apt-get install gstreamer1.0-plugins-good`

where 'good' is replaced with 'base', 'bad', 'ugly', et cetera. The names mean exactly what you 
think. Exact commands can be found in "GStreamer Installation Instructions for Linux".

## Overview

Firstly, to use GStreamer, one must always call

`gst.init()`

GStreamer is a general-purpose audio/video/anything streaming library. The fundamental unit of
GStreamer is the element, all of which have source and sink pads, which are their interface for 
sending and receiving data buffers. The most common types of elements are:

 - Sources/Sinks
 - Encoders/Decoders
 - Parsers
 - Converters
 - Muxers/Demuxers

Before data can begin to flow, the elements must be linked, source pad to sink pad, and a common
data format (e.g., RGBx, H264 bytestream) for each pad pair must be negotiated. In most cases 
this can be handled automatically, but GStreamer allows for the filtering of data formats using
caps, short for capabilities. This also means that element source and sink pads must be capable of
communicating in the same format, otherwise the elements will fail to be linked.

Elements can be grouped together inside wrappers called bins, which allow one to collectively
control all elements inside. The pipeline is a special bin meant to contain all elements and thus 
has special functionalities, such as a bus on which elements post messages.

Nearly all elements are provided by external plugins which may or may not be available depending on
the device. Documentation is shoddy at best (hence the categorization of plugins based on doc
quality), so it is recommended to use

`gst-inspect-1.0`

to list installed plugins and

`gst-inspect-1.0 <plugin-name>`

to list plugin properties, signals, formats, etc.

## Resources

GStreamer Installation Instructions for Linux:

https://gstreamer.freedesktop.org/documentation/installing/on-linux.html

PyGObject Bindings:

https://lazka.github.io/pgi-docs/#Gst-1.0

Plugins List:

https://gstreamer.freedesktop.org/documentation/plugins_doc.html?gi-language=python

API Tutorial in C (Python tutorial lacks Python example code):

https://gstreamer.freedesktop.org/documentation/application-development/basics/helloworld.html?gi-language=c

Jetson-specific Guide

https://developer.download.nvidia.com/embedded/L4T/r32_Release_v1.0/Docs/Accelerated_GStreamer_User_Guide.pdf?ov0eYdjHbeRjEmDf7h4mlBuKvZG8jjdjgkshkTmPs1YoWOlJwyR4hHBKB4AVssH2Ap8yUsTYRxDD71KCHYMihM2t6uHUC97ALw3i_xydp-wlowtP1VfRK_qhoC8zhoIUz4AxrE9Zc56IO4EjzmHTwqTbBDrwh-LLi0h9gDy6yUqETtVn3sk
