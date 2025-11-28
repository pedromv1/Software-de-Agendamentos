from tkinter import *
from tkinter import ttk, messagebox
from datetime import datetime
import json

# Lista para armazenar os eventos
events = []

# Variável para rastrear se estamos editando um evento e qual índice
editing_index = None


def save_events():
    """Salva os eventos em um arquivo JSON."""
    try:
        with open('events.json', 'w') as f:
            json.dump([{'datetime': e['datetime'].isoformat(),
                        'location': e['location'], 'people': e['people']} for e in events], f)
    except Exception as e:
        error_label.config(text=f"Erro ao salvar eventos: {str(e)}", fg="red")


def load_events():
    """Carrega os eventos de um arquivo JSON."""
    try:
        with open('events.json', 'r') as f:
            data = json.load(f)
            global events
            events = [{'datetime': datetime.fromisoformat(
                d['datetime']), 'location': d['location'], 'people': d['people']} for d in data]
    except FileNotFoundError:
        pass
    except Exception as e:
        error_label.config(
            text=f"Erro ao carregar eventos: {str(e)}", fg="red")


def validate_date(char):
    return char.isdigit()


def validate_time(char):
    return char.isdigit()


def format_date(*args):
    text = date_var.get()
    clean = ''.join(c for c in text if c.isdigit())
    clean = clean[:8]
    formatted = ''
    for i, c in enumerate(clean):
        formatted += c
        if i in [1, 3]:
            formatted += '/'
    date_var.set(formatted)
    if len(clean) == 8:
        time_entry.focus_set()


def format_time(*args):
    text = time_var.get()
    clean = ''.join(c for c in text if c.isdigit())
    clean = clean[:4]
    formatted = ''
    for i, c in enumerate(clean):
        formatted += c
        if i == 1:
            formatted += ':'
    time_var.set(formatted)
    if len(clean) == 4:
        location_entry.focus_set()


def save_event():
    global events, editing_index
    date_raw = date_entry.get()
    time_raw = time_entry.get()
    location = location_entry.get().strip()
    people = people_entry.get().strip()

    if not all([date_raw, time_raw, location, people]):
        error_label.config(text="Preencha todos os campos.", fg="red")
        return

    date = date_raw.replace('/', '')
    time = time_raw.replace(':', '')
    if len(date) != 8 or len(time) != 4:
        error_label.config(text="Formato inválido.", fg="red")
        return

    try:
        dt = datetime.strptime(date + ' ' + time, '%d%m%Y %H%M')
        if dt <= datetime.now():
            raise ValueError("Evento deve ser no futuro.")
    except ValueError as e:
        error_label.config(text=f"Erro: {str(e)}", fg="red")
        return

    conflicting_events = [e for e in events if e['datetime'] == dt]
    if editing_index is not None:
        conflicting_events = [
            e for e in conflicting_events if events.index(e) != editing_index]
    if conflicting_events:
        messagebox.showwarning(
            "Aviso", "Já existe um agendamento nesta data e hora.")
        return

    if editing_index is not None:
        events[editing_index] = {'datetime': dt,
                                 'location': location, 'people': people}
        editing_index = None
        add_button.config(text="Adicionar Evento")
        cancel_button.grid_remove()
        error_label.config(text="Evento alterado com sucesso!", fg="green")
    else:
        events.append({'datetime': dt, 'location': location, 'people': people})
        error_label.config(text="Evento adicionado!", fg="green")

    save_events()
    date_var.set('')
    time_var.set('')
    location_entry.delete(0, END)
    people_entry.delete(0, END)
    update_next_event()
    update_future_events_list()


def edit_event():
    global editing_index
    selected = future_listbox.curselection()
    if not selected:
        error_label.config(text="Selecione um evento para editar.", fg="red")
        return

    now = datetime.now()
    future_events = [e for e in events if e['datetime'] > now]
    future_events.sort(key=lambda x: x['datetime'], reverse=True)
    if selected[0] < len(future_events):
        event = future_events[selected[0]]
        editing_index = events.index(event)

        date_var.set(event['datetime'].strftime('%d/%m/%Y'))
        time_var.set(event['datetime'].strftime('%H:%M'))
        location_entry.delete(0, END)
        location_entry.insert(0, event['location'])
        people_entry.delete(0, END)
        people_entry.insert(0, event['people'])

        add_button.config(text="Salvar Alterações")
        cancel_button.grid()
        error_label.config(text="", fg="black")
    else:
        error_label.config(text="Erro ao editar evento.", fg="red")


def delete_event():
    global events
    selected = future_listbox.curselection()
    if not selected:
        error_label.config(text="Selecione um evento para apagar.", fg="red")
        return

    now = datetime.now()
    future_events = [e for e in events if e['datetime'] > now]
    future_events.sort(key=lambda x: x['datetime'], reverse=True)
    if selected[0] < len(future_events):
        event_to_delete = future_events[selected[0]]
        events.remove(event_to_delete)
        save_events()
        update_next_event()
        update_future_events_list()
        error_label.config(text="Evento apagado com sucesso.", fg="green")
    else:
        error_label.config(text="Erro ao apagar evento.", fg="red")


def view_event_details():
    selected = future_listbox.curselection()
    if not selected:
        error_label.config(
            text="Selecione um evento para ver detalhes.", fg="red")
        return

    now = datetime.now()
    future_events = [e for e in events if e['datetime'] > now]
    future_events.sort(key=lambda x: x['datetime'], reverse=True)
    if selected[0] < len(future_events):
        event = future_events[selected[0]]
        details = f"Data e Hora: {event['datetime'].strftime('%d/%m/%Y %H:%M')}\nLocal: {event['location']}\nQuem: {event['people']}"
        messagebox.showinfo("Detalhes do Evento", details)
    else:
        error_label.config(text="Erro ao obter detalhes do evento.", fg="red")


def update_next_event():
    now = datetime.now()
    future_events = [e for e in events if e['datetime'] > now]
    if future_events:
        next_event = min(future_events, key=lambda x: x['datetime'])
        next_label.config(
            text=f"Próximo evento: {next_event['datetime'].strftime('%d/%m/%Y %H:%M')} em {next_event['location']} com {next_event['people']}")
    else:
        next_label.config(text="Nenhum evento futuro.")


def update_future_events_list():
    now = datetime.now()
    future_events = [e for e in events if e['datetime'] > now]
    future_listbox.delete(0, END)
    if future_events:
        future_events.sort(key=lambda x: x['datetime'], reverse=True)
        for event in future_events:
            future_listbox.insert(
                END, event['datetime'].strftime('%d/%m/%Y %H:%M'))
    else:
        future_listbox.insert(END, "Nenhum evento futuro.")


root = Tk()
root.title("Calendário de Eventos")
root.geometry("1200x800")
root.resizable(True, True)
root.configure(bg='#f0f0f0')

style = ttk.Style()
style.configure('TLabel', font=('Arial', 16), background='#f0f0f0')
style.configure('TEntry', font=('Arial', 16))
style.configure('TButton', font=('Arial', 16), padding=10)
style.configure('TFrame', background='#f0f0f0')

main_frame = ttk.Frame(root, padding=20)
main_frame.pack(fill=BOTH, expand=True)

# Frame para campos de entrada
input_frame = ttk.Frame(main_frame, relief='groove', borderwidth=2)
input_frame.grid(row=0, column=0, columnspan=2, pady=10, sticky='ew')

date_var = StringVar()
date_var.trace_add("write", format_date)

time_var = StringVar()
time_var.trace_add("write", format_time)

ttk.Label(input_frame, text="Data (DD/MM/YYYY):").grid(row=0,
                                                       column=0, sticky='w', pady=5)
date_entry = ttk.Entry(input_frame, textvariable=date_var, validate="key",
                       validatecommand=(root.register(validate_date), '%S'), width=20)
date_entry.grid(row=0, column=1, pady=5, padx=10, sticky='w')

ttk.Label(input_frame, text="Hora (HH:MM):").grid(
    row=1, column=0, sticky='w', pady=5)
time_entry = ttk.Entry(input_frame, textvariable=time_var, validate="key",
                       validatecommand=(root.register(validate_time), '%S'), width=20)
time_entry.grid(row=1, column=1, pady=5, padx=10, sticky='w')

ttk.Label(input_frame, text="Local:").grid(row=2, column=0, sticky='w', pady=5)
location_entry = ttk.Entry(input_frame, width=20)
location_entry.grid(row=2, column=1, pady=5, padx=10, sticky='w')

ttk.Label(input_frame, text="Quem:").grid(row=3, column=0, sticky='w', pady=5)
people_entry = ttk.Entry(input_frame, width=20)
people_entry.grid(row=3, column=1, pady=5, padx=10, sticky='w')

# Botão para adicionar/salvar evento
add_button = ttk.Button(
    main_frame, text="Adicionar Evento", command=save_event)
add_button.grid(row=1, column=0, columnspan=2, pady=20)

location_entry.bind('<Return>', lambda e: people_entry.focus_set())
people_entry.bind('<Return>', lambda e: add_button.focus_set())

error_label = ttk.Label(main_frame, text="", foreground="red")
error_label.grid(row=2, column=0, columnspan=2, pady=10)

next_label = ttk.Label(
    main_frame, text="Próximo evento: Nenhum", font=('Arial', 16, 'bold'))
next_label.grid(row=3, column=0, columnspan=2, pady=20)

future_frame = ttk.Frame(main_frame, relief='groove', borderwidth=2)
future_frame.grid(row=4, column=0, columnspan=2, pady=10, sticky='nsew')

ttk.Label(future_frame, text="Eventos Futuros:").pack(pady=5)
future_listbox = Listbox(future_frame, font=(
    'Arial', 16), height=10, bg='white', selectbackground='#cce7ff')
future_listbox.pack(side=LEFT, fill=BOTH, expand=True, padx=5)

scrollbar = ttk.Scrollbar(future_frame, orient=VERTICAL,
                          command=future_listbox.yview)
future_listbox.config(yscrollcommand=scrollbar.set)
scrollbar.pack(side=RIGHT, fill=Y)

button_frame = ttk.Frame(future_frame)
button_frame.pack(side=RIGHT, padx=10)

view_button = ttk.Button(
    button_frame, text="Ver Especificações", command=view_event_details)
view_button.pack(pady=5)

edit_button = ttk.Button(
    button_frame, text="Editar Evento", command=edit_event)
edit_button.pack(pady=5)

delete_button = ttk.Button(
    button_frame, text="Apagar Evento Selecionado", command=delete_event)
delete_button.pack(pady=5)


def clear_fields():
    date_var.set('')
    time_var.set('')
    location_entry.delete(0, END)
    people_entry.delete(0, END)
    error_label.config(text="")


main_frame.columnconfigure(0, weight=1)
main_frame.columnconfigure(1, weight=1)
main_frame.rowconfigure(4, weight=1)

clear_button = ttk.Button(
    main_frame, text="Limpar Campos", command=clear_fields)
clear_button.grid(row=1, column=0, sticky='w', pady=20, padx=10)


def cancel_edit():
    global editing_index
    editing_index = None
    add_button.config(text="Adicionar Evento")
    cancel_button.grid_remove()
    clear_fields()
    error_label.config(text="Edição cancelada.", fg="orange")


cancel_button = ttk.Button(
    main_frame, text="Cancelar Alterações", command=cancel_edit)
cancel_button.grid(row=1, column=1, sticky='e', pady=20, padx=10)
cancel_button.grid_remove()

load_events()
update_next_event()
update_future_events_list()


def periodic_update():
    update_next_event()
    update_future_events_list()
    root.after(5000, periodic_update)


periodic_update()

root.mainloop()
