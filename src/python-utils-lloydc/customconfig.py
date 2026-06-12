import tkinter as tk
import tkinter.filedialog as filedialog
import yaml # pip install --upgrade pyyaml
import os


class CustomConfig:
    """
    A class to hold and control custom config.
    Instantiates a Tkinter dialog based off a specification config yaml file, allowing the user to enter specific
    config values in each field, or to link off to and load a premade config file. These values are then stored in a 
    class-level dictionary to be accessed later by the main application. 
    The dialog also has a button to save the current config to a yaml file, allowing the user to save their config for later use.

    The config specification yaml file should be structured as follows:
    config_key:
        type: string/integer/boolean (determines the type of input field shown in the dialog)
        label: "Label to show in the dialog for this config field" (optional, defaults to the config key if not specified)
        description: "A description of this config field to show in the dialog" (optional)
        default: default value to pre-populate the input field with (optional)
        validation: a set of validation rules for this field (not implemented yet, optional)
    """

    # Dictionary to hold the tkVars for each config value
    config_vars: dict = {}
    # Dictionary to hold the current config values (updated when user clicks "Use This Config")
    config_values: dict = {}
    # Dictionary to hold the specification for each config field
    config_spec: dict = {}
    # Main dialog window
    dialog_window: tk.Tk = None
    # Row counter for placing widgets in the dialog grid
    row_counter: int = 0

    def __init__(self, spec_file_path: str, initial_config_file_path: str = None, dialog_title: str = "Custom Configuration", dialog_size: str = "600x900"):
        """Initializes the CustomConfig dialog based on the given specification file.
        
        Args:
            spec_file_path (str): The path to the YAML configuration specification file to load.
            initial_config_file_path (str, optional): An optional path to a YAML configuration file to initially populate the load field with (does not autoload the config). Defaults to None.
            dialog_title (str, optional): The title of the configuration dialog window. Defaults to "Custom Configuration".
            dialog_size (str, optional): The size of the dialog window in the format "widthxheight". Defaults to "600x900".
        
        Side Effects:
            - Updates self.config_spec with the loaded specification from the given file.
            - Creates and displays a Tkinter dialog window for configuration input, blocking further code execution until the window is closed.
        """
        self.load_config_spec(spec_file_path)
        self.dialog_window = tk.Tk()
        self.dialog_window.title(dialog_title)
        self.dialog_window.geometry(dialog_size)
        # Set up 2 column layout (labels on left, input fields on right)
        self.dialog_window.columnconfigure(0, weight=1)
        self.dialog_window.columnconfigure(1, weight=1)

        title = tk.Label(self.dialog_window, text=dialog_title, font=("Arial", 16))
        title.grid(row=self.row_counter, column=0, columnspan=2, pady=10)
        self.row_counter += 1

        # option to load config from file
        loaded_path = tk.StringVar()
        if initial_config_file_path is not None:
            loaded_path.set(initial_config_file_path)

        load_file_button = tk.Button(self.dialog_window, text="Choose Config File", command=lambda: self.browse_file(loaded_path))
        load_file_button.grid(row=self.row_counter, column=0, sticky="ns", columnspan=1, pady=10, padx=5)

        loaded_path_entry = tk.Entry(self.dialog_window, textvariable=loaded_path)
        loaded_path_entry.grid(row=self.row_counter, column=1, sticky="nesw", columnspan=1, pady=10, padx=5)
        self.row_counter += 1

        load_button = tk.Button(self.dialog_window, text="Load Config from File", command=lambda: self.load_config_from_file(loaded_path.get()))
        load_button.grid(row=self.row_counter, column=0, sticky="ns", pady=10, padx=5)
        
        # Save button to save current config to file
        save_path = tk.StringVar()

        save_button = tk.Button(self.dialog_window, text="Save Config to File", command=lambda: self.save_config_to_file(save_path))
        save_button.grid(row=self.row_counter, column=1, pady=10, padx=5)
        self.row_counter += 1

        manual_heading = tk.Label(self.dialog_window, text="Manual Configuration", font=("Arial", 14))
        manual_heading.grid(row=self.row_counter, column=0, columnspan=2, pady=10)
        self.row_counter += 1

        self.construct_dialog()

        finish_button = tk.Button(self.dialog_window, text="Use This Config", command=self.set_config_values_and_close)
        finish_button.grid(row=self.row_counter, column=0, columnspan=2, pady=20)
        self.row_counter += 1

        self.dialog_window.mainloop()

    def set_config_values_and_close(self):
        """Populates the config_values dictionary with the current values from the tkVars, then closes the dialog.

        Runs through each config variable in the config_vars dictionary, gets its current value using the get() method, and stores it in
        the config_values dictionary under the same key. Finally, it destroys the dialog window to close it and resume the main program execution.
        Side Effects: 
        - Updates the self.config_values dictionary with the current values from the dialog's input fields (using self.config_vars).
        - Destroys the dialog window.
        """
        # This function is called when the user clicks the "Use This Config" button. It gathers the current config values
        # from the dialog and stores them in the config_values dictionary, then closes the dialog.
        for key, var in self.config_vars.items():
            self.config_values[key] = var.get()
        self.dialog_window.destroy()

    def save_config_to_file(self, tk_var: tk.StringVar):
        """Saves the current configuration to a file specified by the given tk.StringVar.

        Makes use of the self.save_file() method to open a file dialog and get the desired save location from the user. 
        Then it gathers the current config values from the dialog's input fields (using self.config_vars), and writes them to a YAML file at the specified location.

        Args:
            tk_var (tk.StringVar): A Tkinter StringVar used to hold the file path to save the configuration.

        Side Effects:
            - Writes the current configuration values to the specified file.
        """
        self.save_file(tk_var)
        file_path = tk_var.get()
        if not file_path:
            print("Error: No file path specified for saving config.")
            return
        
        # Gather current config values into a dictionary
        config_to_save = {key: var.get() for key, var in self.config_vars.items()}
        with open(file_path, 'w') as configFile:
            yaml.dump(config_to_save, configFile)

    def load_config_from_file(self, file_path: str):
        """Loads configuration values from a specified YAML file and updates the dialog's input fields accordingly.

        Args:
            file_path (str): The path to the YAML configuration file to load.

        Side Effects:
            - Updates the dialog's input fields with the loaded configuration values.
        """
        if not os.path.isfile(file_path):
            print(f"Error: Configuration file '{file_path}' not found.")
            return

        with open(file_path, 'r') as configFile:
            configData = yaml.safe_load(configFile)

        if configData is None:
            print(f"Error: Configuration file '{file_path}' is empty.")
            return
        
        # Update config values in dialog
        for key, value in configData.items():
            if key in self.config_vars:
                self.config_vars[key].set(value)
            else:
                print(f"Warning: Config key '{key}' in file not found in dialog specification. Ignoring.")

    def load_config_spec(self, spec_file: str):
        """Loads the configuration specification from a YAML file and stores it in the config_spec dictionary.
        
        Args:
            spec_file (str): The path to the YAML configuration specification file to load.

        Side Effects:
            - Updates the config_spec dictionary with the loaded specification.
        """
        if not os.path.isfile(spec_file):
            print(f"Error: Configuration file '{spec_file}' not found. Using default settings.")
            return None

        with open(spec_file, 'r') as configFile:
            configData = yaml.safe_load(configFile)

        if configData is None:
            print(f"Error: Configuration file '{spec_file}' is empty. Using default settings.")
            return None
        
        self.config_spec = configData

    def input_type_to_field(self, input_type: str, config_handle: str):
        """Creates a Tkinter input field widget based on the specified input type, and creates the variable holder for the config value.

        Args:
            input_type (str): The type of input field to create (e.g., "string", "integer", "boolean").
            config_handle (str): The key to use for storing the associated Tkinter variable in the config_vars dictionary.

        Returns:
            tk.Widget: A Tkinter widget corresponding to the specified input type.

        Side Effects:
            - Updates self.config_vars with a new tkVar of the appropriate type for the given config_handle.
        
        """
        if input_type == "string":
            self.config_vars[config_handle] = tk.StringVar()
            return tk.Entry(self.dialog_window, textvariable=self.config_vars[config_handle])
        elif input_type == "integer":
            self.config_vars[config_handle] = tk.IntVar()
            return tk.Entry(self.dialog_window, textvariable=self.config_vars[config_handle])
        elif input_type == "boolean":
            self.config_vars[config_handle] = tk.BooleanVar()
            return tk.Checkbutton(self.dialog_window, variable=self.config_vars[config_handle])
        # elif input_type == "file":
        #     self.config_vars[config_handle] = tk.StringVar()
        #     entry = tk.Entry(self.dialog_window, textvariable=self.config_vars[config_handle])
        #     button = tk.Button(self.dialog_window, text="Browse", command=lambda: self.browse_file(self.config_vars[config_handle]))
        #     return entry, button
        else:
            print(f"Warning: Unsupported input type '{input_type}'. Defaulting to string.")
            return tk.Entry(self.dialog_window)

    def browse_file(self, tk_var: tk.StringVar):
        """Opens a file dialog for the user to choose a file, and sets the given tk.StringVar to the selected file path."""
        file_path = filedialog.askopenfilename()
        if file_path:
            tk_var.set(file_path)

    def save_file(self, tk_var: tk.StringVar):
        """Opens a file dialog for the user to choose a location to save a file, and sets the given tk.StringVar to the selected file path."""
        file_path = filedialog.asksaveasfilename(defaultextension=".yml", filetypes=[("YAML files", "*.yml"), ("All files", "*.*")])
        if file_path:
            tk_var.set(file_path)

    def construct_dialog(self):
        """Constructs the configuration dialog inputs based on the loaded specification.

        Side Effects:
            - Creates and arranges Tkinter widgets in the dialog window.
            - Updates self.config_vars with Tkinter variables for each configuration option.
        """
        for config, data in self.config_spec.items():
            handle = config
            type = data.get("type", "string")
            default_value = data.get("default", "")
            config_label = data.get("label", config)
            description = data.get("description", "")
            validation = data.get("validation", None) # As yet unimplemented
            
            # Create label and input field
            label = tk.Label(self.dialog_window, text=config_label)
            input_field = self.input_type_to_field(type, handle)
            
            # Set default value if specified
            if default_value != "":
                self.config_vars[handle].set(default_value)
            
            # Add label and input field to dialog
            label.grid(row=self.row_counter, column=0, sticky="w", padx=10, pady=5)
            input_field.grid(row=self.row_counter, column=1, sticky="ew", padx=10, pady=5)
            self.row_counter += 1
            
            # Add description if specified
            if description != "":
                description_label = tk.Label(self.dialog_window, text=description, font=("Arial", 8), fg="black")
                description_label.grid(row=self.row_counter, column=0, columnspan=2, padx=10, pady=0)
                self.row_counter += 1
            
            # Add validation if specified (not implemented yet)
            # if validation is not None:
            #     pass