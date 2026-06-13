from rail_gui.app import MainApp
import time

app = MainApp()
print("App created, current module:", app.current_module)
mod = app.modules[app.current_module]
print("Invoking calculate() on module:", type(mod).__name__)
try:
    mod.calculate()
    print("calculate() invoked without raising")
except Exception as e:
    print("calculate() raised:", repr(e))

# process events briefly to let GUI callbacks run
end = time.time() + 1.0
while time.time() < end:
    try:
        app.update()
    except Exception as e:
        print("app.update() exception:", repr(e))
        break
    time.sleep(0.01)

print("Test finished")
app.destroy()
