Stack-up merger
===============

The **Stack-up Merger** extension merges two Ansys control-file (technology XML) stack-ups into one XML file.
The left stack-up is inserted into the right (reference) stack-up, either above or below a selected layer
or at a given elevation.

The extension provides a graphical user interface (GUI) for configuration,
or it can be used in batch mode via command line arguments.


Features
--------

- Load control XML files or technology files (``.ircx``, ``.itf``, ``.ict``). Technology files are converted
  to a control XML with ``anstranslator``, using an optional layer map and layer filter file.
- Show both stack-ups as a scaled cross-section and as a layer table, with zoom and thickness normalization.
- Insert the left stack-up above or below a dielectric, conductor or via layer of the right stack-up,
  or at a specific elevation (optionally snapped to a dielectric boundary).
- Three placement modes:

  - **Insert**: push the base layers above the insertion point up.
  - **Parallel (overlay)**: keep the base elevations, no height is added.
  - **Replace**: the left layers replace the conflicting base layers; layers and vias are cut or re-linked.

- Optionally flip the inserted stack-up upside down and convert its dielectrics to conductor layers
  (materials kept), with a configurable filler dielectric.
- Resolve name conflicts of materials, dielectrics and layers with a configurable suffix.
- Preview the merged stack-up and the merge report before exporting the merged XML.
- Supports both light and dark themes for the GUI.


Using the extension
-------------------

1. Open the **Automation** tab in the HFSS 3D Layout interface.
2. Locate and click the **Stack-up Merger** icon under the Extension Manager.
3. Click **Load Tech...** for the left (to insert) and the right (reference) stack-ups. The dialog has:

   - **Technology File**: control ``.xml``, or a technology file ``.ircx``, ``.itf`` or ``.ict``.
   - **Layer Map**: optional ``.map`` or ``.layermap`` file.
   - **Layer Filter**: optional ``.txt`` file, only used for technology files.

   **Swap** exchanges the left and right stack-ups.
4. Choose the position: select a layer in the right viewer and pick **Above** or **Below**, or enter an
   elevation. The red marker shows the insertion point.
5. Choose the placement, the dielectric conversion and filler, the flip, the name suffix and the other
   control-file sections to keep.
6. Click **Preview merged stack-up** to show the result and the merge report, then
   **Merge and export XML** to save the merged stack-up.

.. note::

   Encrypted technology files are not supported. The converted control XML files are stored in the
   ``stackup_merger`` folder of the temporary directory.


Command line
------------

The extension can also be used directly via the command line for batch processing. Passing any argument
runs the extension in batch mode, for example:

.. code:: console

   python stackup_merger.py --left_path left.xml --right_path right.xml --mode layer --side above --layer conductor:metal1 --placement replace --output_path merged.xml

.. toctree::
   :maxdepth: 2

   ../commandline
