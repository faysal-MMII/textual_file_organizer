import os
import shutil
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Input, Button, Label, ListView, ListItem
from textual.containers import Horizontal, Vertical

CATEGORIES = {
    'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp'],
    'Documents': ['.pdf', '.docx', '.doc', '.txt', '.xlsx', '.csv'],
    'Audio': ['.mp3', '.wav', '.flac', '.aac'],
    'Video': ['.mp4', '.mkv', '.avi', '.mov'],
    'Archives': ['.zip', '.tar', '.gz', '.rar'],
    'Code': ['.py', '.js', '.html', '.css', '.json'],
}

def categorize_files(folder):
    result = {}
    for f in os.listdir(folder):
        full = os.path.join(folder, f)
        if not os.path.isfile(full):
            continue
        ext = os.path.splitext(f)[1].lower()
        category = 'Others'
        for cat, exts in CATEGORIES.items():
            if ext in exts:
                category = cat
                break
        result.setdefault(category, []).append(full)
    return result

def move_files(categorized, dest):
    log = []
    for category, files in categorized.items():
        cat_dir = os.path.join(dest, category)
        os.makedirs(cat_dir, exist_ok=True)
        for f in files:
            shutil.move(f, os.path.join(cat_dir, os.path.basename(f)))
            log.append(f"{os.path.basename(f)} → {category}")
    return log

class FileOrganizerApp(App):
    CSS = """
    Screen { padding: 1; }
    Horizontal { height: auto; margin-bottom: 1; }
    Input { width: 1fr; margin-right: 1; }
    ListView { height: 20; border: solid green; }
    Label { margin-bottom: 1; }
    """

    BINDINGS = [("q", "quit", "Quit")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Label("Source Folder:")
        yield Horizontal(
            Input(placeholder="/path/to/source", id="source"),
            Button("Scan", id="scan", variant="primary"),
        )
        yield Label("Destination Folder:")
        yield Input(placeholder="/path/to/destination", id="dest")
        yield Label("Preview:")
        yield ListView(id="preview")
        yield Button("Organise", id="organise", variant="success")
        yield Label("", id="status")
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "scan":
            self.scan()
        elif event.button.id == "organise":
            self.organise()

    def scan(self):
        source = self.query_one("#source", Input).value.strip()
        preview = self.query_one("#preview", ListView)
        status = self.query_one("#status", Label)
        preview.clear()
        if not os.path.isdir(source):
            status.update("[red]Invalid source folder.[/red]")
            return
        self._categorized = categorize_files(source)
        for category, files in self._categorized.items():
            preview.append(ListItem(Label(f"{category}: {len(files)} file(s)")))
        status.update(f"[green]Found {sum(len(v) for v in self._categorized.values())} files.[/green]")

    def organise(self):
        dest = self.query_one("#dest", Input).value.strip()
        status = self.query_one("#status", Label)
        if not hasattr(self, '_categorized') or not self._categorized:
            status.update("[red]Scan a folder first.[/red]")
            return
        if not dest:
            status.update("[red]Enter a destination folder.[/red]")
            return
        log = move_files(self._categorized, dest)
        status.update(f"[green]Done. Moved {len(log)} files.[/green]")

if __name__ == "__main__":
    FileOrganizerApp().run()