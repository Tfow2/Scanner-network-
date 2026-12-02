import ipywidgets as widgets

url_input = widgets.Text(description='URL Cible:', placeholder='Entrez l\'URL à auditer (ex: google.com)', style={'description_width': 'initial'}, layout=widgets.Layout(width='auto'))

output_widget = widgets.Output()

def on_button_clicked(b):
    with output_widget:
        executer_framework_global(url_input.value, output_widget)


button = widgets.Button(description="Lancer l'Audit", button_style='success')
button.on_click(on_button_clicked)

display(url_input, button, output_widget)
