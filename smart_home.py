import asyncio
import flet as ft
from flet import LineChart, LineChartData, LineChartDataPoint
from datetime import datetime
import random

def main(page: ft.Page):
    page.title = "Smart Home Controller + Simulator"
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.LIGHT

    # navigation system
    current_view = ft.Column()  # placeholder container
    current_device_details = None  # track which details page is open

    def navigate_to(page_name: str):
        nonlocal current_device_details
        if page_name == "overview":
            current_view.controls = [overview]
            current_device_details = None
        elif page_name == "statistics":
            current_view.controls = [statistics_page]
            current_device_details = None
        elif page_name.startswith("details_"):
            device_name = page_name.replace("details_", "")
            show_details_page(device_name)
        page.update()

    # region details
    details_title = ft.Text("Details", size=30, weight=ft.FontWeight.BOLD)
    details_page = ft.Column(
        spacing=20,
        controls=[
            details_title,
            ft.Text("placeholder"),
            ft.ElevatedButton("Back to Overview", on_click=lambda e: navigate_to("overview")),
        ]
    )
    # endregion

    # region widget variables
    light_status = ["OFF"]
    light_button = ft.ElevatedButton("Turn ON")
    light_status_text = ft.Text(f"Status: {light_status[0]}")
    light_icon = ft.Icon(ft.Icons.LIGHTBULB_CIRCLE_OUTLINED, size=40)
    # endregion

    # region door widget variables
    door_status = ["LOCKED"]
    door_button = ft.ElevatedButton("Unlock")
    door_status_text = ft.Text(f"Status: {door_status[0]}")
    door_icon = ft.Icon(ft.Icons.DOOR_BACK_DOOR_ROUNDED)
    # endregion

    # region thermostat widget variables
    thermostat_value_text = ft.Text("Temperature: 20°C")
    thermostat_slider = ft.Slider(min=10, max=30, value=20, width=300)
    # endregion

    # region fan widget variables
    fan_value_text = ft.Text("Fan Speed: 0")
    fan_icon = ft.Icon(ft.Icons.WIND_POWER_OUTLINED)
    fan_slider = ft.Slider(min=0, max=3, divisions=3, value=0, width=300)
    # endregion

    # region energy tracking
    energy_data_points_light = []
    energy_data_points_thermostat = []
    energy_data_points_fan = []
    energy_data_points_total = []
    time_counter = 0
    total_energy = 0  # Wh

    current_power_text = ft.Text("Current power: 0 W")
    total_energy_text = ft.Text("Total: 0 Wh")

    energy_chart = LineChart(
        data_series=[
            LineChartData(
                data_points=[],
                stroke_width=3,
                color=ft.Colors.AMBER,
                curved=True,
            ),
            LineChartData(
                data_points=[],
                stroke_width=3,
                color=ft.Colors.RED,
                curved=True,
            ),
            LineChartData(
                data_points=[],
                stroke_width=3,
                color=ft.Colors.BLUE,
                curved=True,
            ),
            LineChartData(
                data_points=[],
                stroke_width=3,
                color=ft.Colors.GREEN,
                curved=True,
            ),
        ],
        border=ft.Border(
            bottom=ft.BorderSide(4, ft.Colors.with_opacity(0.5, ft.Colors.ON_SURFACE))
        ),
        left_axis=ft.ChartAxis(
            labels=[
                ft.ChartAxisLabel(
                    value=10,
                    label=ft.Text("10W", size=10),
                ),
                ft.ChartAxisLabel(
                    value=20,
                    label=ft.Text("20W", size=10),
                ),
                ft.ChartAxisLabel(
                    value=30,
                    label=ft.Text("30W", size=10),
                ),
                ft.ChartAxisLabel(
                    value=40,
                    label=ft.Text("40W", size=10),
                ),
                ft.ChartAxisLabel(
                    value=50,
                    label=ft.Text("50W", size=10),
                ),
                ft.ChartAxisLabel(
                    value=60,
                    label=ft.Text("60W", size=10),
                ),
                ft.ChartAxisLabel(
                    value=70,
                    label=ft.Text("70W", size=10),
                ),
            ],
            labels_size=30,
        ),
        horizontal_grid_lines=ft.ChartGridLines(
            interval=10,
            color=ft.Colors.with_opacity(0.3, ft.Colors.GREY),
            width=1,
        ),
        min_y=0,
        max_y=80,
        animate=200,
        tooltip_bgcolor=ft.Colors.with_opacity(0.8, ft.Colors.BLUE_GREY),
        expand=True,
        height=250
    )

    chart_legend = ft.Row(
        spacing=20,
        controls=[
            ft.Row([ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.AMBER, size=14), ft.Text("Light", size=12)]),
            ft.Row([ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.RED, size=14), ft.Text("Thermostat", size=12)]),
            ft.Row([ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.BLUE, size=14), ft.Text("Fan", size=12)]),
            ft.Row([ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.GREEN, size=14), ft.Text("Total", size=12)]),
        ]
    )
    # endregion

    # region action logs
    # global action log
    stats_log_list = ft.ListView(
        height=300,
        spacing=5,
        auto_scroll=True,
    )
    device_logs = {"light": [], "door": [], "thermostat": [], "fan": []}
    device_log_tables = {}  # DataTable per device
    # endregion

    top_banner = ft.Container(
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text("Smart Home Controller", size=25, weight=ft.FontWeight.BOLD, color= "#112947"),
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.TextButton("Overview", icon=ft.Icons.HOME, on_click=lambda e: navigate_to("overview")),
                        ft.TextButton("Statistics", icon=ft.Icons.INSERT_CHART_OUTLINED, on_click=lambda e: navigate_to("statistics")),
                    ]
                )
            ]
        ),
        padding=10,
        bgcolor=ft.Colors.BLUE_GREY_50,
        border_radius=10
    )

    def refresh_details(device_name):
        if current_device_details == device_name:
            show_details_page(device_name)

    def update_light(e):
        light_status[0] = "ON" if light_status[0] == "OFF" else "OFF"
        light_icon.name = ft.Icons.LIGHTBULB_CIRCLE_ROUNDED if light_status[0] == "ON" else ft.Icons.LIGHTBULB_CIRCLE_OUTLINED
        light_button.text = f"Turn {'OFF' if light_status[0] == 'ON' else 'ON'}"
        light_status_text.value = f"Status: {light_status[0]}" 
        device_logs["light"].append(f"{datetime.now().strftime('%H:%M:%S')} - Turned {light_status[0]}")
        print(f"Light logs: {device_logs['light']}")  # Debug
        refresh_details("light")
        refresh_stats_log()
        page.update()

    def update_door(e):
        door_status[0] = "UNLOCKED" if door_status[0] == "LOCKED" else "LOCKED"
        door_icon.name = ft.Icons.DOOR_BACK_DOOR_ROUNDED if door_status[0] == "LOCKED" else ft.Icons.DOOR_BACK_DOOR_OUTLINED
        door_button.text = "Unlock" if door_status[0] == "LOCKED" else "Lock"
        door_status_text.value = f"Status: {door_status[0]}" 
        device_logs["door"].append(f"{datetime.now().strftime('%H:%M:%S')} - {door_status[0]}")
        refresh_details("door")
        refresh_stats_log()
        page.update()

    def update_thermostat(e):
        thermostat_value_text.value = f"Temperature: {int(e.control.value)}°C"
        device_logs["thermostat"].append(f"{datetime.now().strftime('%H:%M:%S')} - Temperature set to {int(e.control.value)}°C")
        refresh_details("thermostat")
        refresh_stats_log()
        page.update()

    def update_fan(e):
        fan_value_text.value = f"Fan Speed: {int(e.control.value)}"
        fan_icon.name = ft.Icons.WIND_POWER_OUTLINED if fan_slider.value == 0 else ft.Icons.WIND_POWER_ROUNDED
        device_logs["fan"].append(f"{datetime.now().strftime('%H:%M:%S')} - Fan speed set to {int(e.control.value)}")
        refresh_details("fan")
        refresh_stats_log()
        page.update()

    light_button.on_click = update_light
    door_button.on_click = update_door
    thermostat_slider.on_change = update_thermostat
    fan_slider.on_change = update_fan

    light_card = ft.Card(
        height=200, width=400,
        content=ft.Container(
            padding=20,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row([light_icon, ft.Text("Living Room Light", size=20, weight=ft.FontWeight.BOLD)]),
                    light_status_text,
                    ft.Text("Tap to switch the light."),
                    ft.Row([ft.ElevatedButton("Details", elevation=False, on_click=lambda e: navigate_to("details_light")), light_button])
                ]
            )
        )
    )

    door_card = ft.Card(
        height=200, width=400,
        content=ft.Container(
            padding=20,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row([door_icon, ft.Text("Front Door", size=20, weight=ft.FontWeight.BOLD)]),
                    door_status_text,
                    ft.Text("Tap to lock/unlock the door."),
                    ft.Row([ft.ElevatedButton("Details", elevation=False, on_click=lambda e: navigate_to("details_door")), door_button])
                ]
            )
        )
    )

    thermostat_card = ft.Card(
        height=200, width=400,
        content=ft.Container(
            padding=20,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row([ft.Icon(ft.Icons.THERMOSTAT, size=40), ft.Text("Thermostat", size=20, weight=ft.FontWeight.BOLD)]),
                    thermostat_value_text,
                    ft.Text("Use slider to change the temperature."),
                    ft.Row([ft.ElevatedButton("Details", elevation=False, on_click=lambda e: navigate_to("details_thermostat")), thermostat_slider])
                ]
            )
        )
    )

    fan_card = ft.Card(
        height=200, width=400,
        content=ft.Container(
            padding=20,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row([fan_icon, ft.Text("Ceiling Fan", size=20, weight=ft.FontWeight.BOLD)]),
                    fan_value_text,
                    ft.Text("Use slider to change the fan speed."),
                    ft.Row([ft.ElevatedButton("Details", elevation=False, on_click=lambda e: navigate_to("details_fan")), fan_slider])
                ]
            )
        )
    )

    # main layout
    overview = ft.Column(
        spacing=10,
        controls=[
            top_banner,
            ft.Text("On/Off devices", italic=True, size=25, weight=ft.FontWeight.BOLD),
            ft.Row([light_card, door_card]),
            ft.Divider(),
            ft.Text("Slider controlled devices", italic=True, size=25, weight=ft.FontWeight.BOLD),
            ft.Row([thermostat_card, fan_card])
        ]
    )

    def get_all_logs_sorted():
        all_logs = []
        for device, logs in device_logs.items():
            for log in logs:
                all_logs.append(f"[{device.capitalize()}] {log}")
        # Sort by timestamp (first 8 characters are HH:MM:SS)
        all_logs.sort(key=lambda x: x.split("] ")[1][:8], reverse=True)
        return all_logs[:50]  # Return latest 50

    def refresh_stats_log():
        stats_log_list.controls = [
            ft.Text(log, size=12) for log in get_all_logs_sorted()
        ]
    
    # statistics layout
    statistics_page = ft.Column(
        spacing=20,
        controls=[
            top_banner,
            ft.Text("Energy Statistics", size=30, weight=ft.FontWeight.BOLD),
            ft.Row(
                spacing=20,
                controls=[
                    ft.Column(
                        expand=2,
                        spacing=10,
                        controls=[
                            current_power_text,
                            total_energy_text,
                            chart_legend,
                            energy_chart,
                        ],
                    ),
                    ft.Container(
                        expand=1,
                        padding=10,
                        border=ft.border.all(1, ft.Colors.GREY_400),
                        border_radius=10,
                        content=ft.Column(
                            spacing=10,
                            controls=[
                                ft.Text("Action Log", size=18, weight=ft.FontWeight.BOLD),
                                stats_log_list
                            ]
                        )
                    )
                ]
            )
        ]
    )

    # details pages
    def show_details_page(device_name):
        nonlocal current_device_details
        current_device_details = device_name

        device_info = {
            "light": {
                "Brand": "Philips",
                "Model": "Hue A19",
                "Description": "Smart LED bulb with 16 million colors and warm-to-cool white light.",
                "Icon": ft.Icons.LIGHTBULB,
                "Link": "https://www.philips-hue.com/"
            },
            "door": {
                "Brand": "Yale",
                "Model": "Smart Lock 123",
                "Description": "Keyless entry smart lock with auto-lock and voice control.",
                "Icon": ft.Icons.LOCK,
                "Link": "https://www.yalehome.com/"
            },
            "thermostat": {
                "Brand": "Nest",
                "Model": "T3007ES",
                "Description": "Learning thermostat that programs itself and saves energy.",
                "Icon": ft.Icons.THERMOSTAT,
                "Link": "https://store.google.com/product/nest_learning_thermostat_3rd_gen"
            },
            "fan": {
                "Brand": "Xiaomi",
                "Model": "Smart Ceiling Fan",
                "Description": "Quiet ceiling fan with smart home integration and breeze modes.",
                "Icon": ft.Icons.WIND_POWER,
                "Link": "https://www.mi.com/"
            },
        }
        
        info = device_info[device_name]

        # product info card
        product_card = ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.ListTile(
                            leading=ft.Icon(info["Icon"], size=40),
                            title=ft.Text(f"{info['Brand']} {info['Model']}", weight=ft.FontWeight.BOLD),
                            subtitle=ft.Text(info["Description"]),
                        ),
                        ft.Row(
                            [
                                ft.TextButton(
                                    "View Product",
                                    icon=ft.Icons.OPEN_IN_NEW,
                                    url=info["Link"]
                                ),
                                ft.TextButton(
                                    "Buy Now",
                                    icon=ft.Icons.SHOPPING_CART,
                                    url=info["Link"]
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.END,
                        ),
                    ]
                ),
                width=450,
                padding=10,
            ),
            elevation=3,
        )

        # Use ListView instead of DataTable
        log_list = ft.ListView(
            height=250,
            spacing=5,
            controls=[
                ft.Text(log, size=14) 
                for log in reversed(device_logs[device_name][-50:])
            ]
        )

        # show message if no logs yet
        if not device_logs[device_name]:
            log_content = ft.Text("No actions recorded yet.", italic=True)
        else:
            log_content = ft.Container(
                content=log_list,
                border=ft.border.all(1, ft.Colors.GREY_400),
                border_radius=5,
                padding=10
            )

        current_view.controls = [
            ft.Column(
                spacing=20,
                controls=[
                    ft.Text(f"{device_name.capitalize()} Details", size=30, weight=ft.FontWeight.BOLD),
                    product_card,
                    ft.Text("Last actions:", weight=ft.FontWeight.BOLD),
                    log_content,
                    ft.ElevatedButton("Back to Overview", on_click=lambda e: navigate_to("overview"))
                ]
            )
        ]
        page.update()

    async def update_energy_loop():
        nonlocal time_counter, total_energy
        while True:
            await asyncio.sleep(1)
            
            light_power = 0
            thermostat_power = 0
            fan_power = 0

            if light_status[0] == "ON":
                light_power = 15 + random.uniform(-2, 2)

            thermostat_base = max(0, int(thermostat_slider.value) - 10)
            if thermostat_base > 0:
                thermostat_power = thermostat_base + random.uniform(-1, 1)
            
            fan_speed = int(fan_slider.value)
            if fan_speed > 0:
                fan_power = (fan_speed * 10) + random.uniform(-1.5, 1.5)
            
            power = round(light_power + thermostat_power + fan_power, 1)
            light_power = round(light_power, 1)
            thermostat_power = round(thermostat_power, 1)
            fan_power = round(fan_power, 1)

            current_power_text.value = f"Current power: {power} W (Light: {light_power} W | Thermostat: {thermostat_power} W | Fan: {fan_power} W)"
            total_energy += power / 3600
            total_energy_text.value = f"Total: {total_energy:.3f} Wh"

            energy_data_points_light.append(LineChartDataPoint(time_counter, light_power))
            energy_data_points_thermostat.append(LineChartDataPoint(time_counter, thermostat_power))
            energy_data_points_fan.append(LineChartDataPoint(time_counter, fan_power))
            energy_data_points_total.append(LineChartDataPoint(time_counter, power))

            time_counter += 1

            energy_chart.data_series[0].data_points = energy_data_points_light[-50:]
            energy_chart.data_series[1].data_points = energy_data_points_thermostat[-50:]
            energy_chart.data_series[2].data_points = energy_data_points_fan[-50:]
            energy_chart.data_series[3].data_points = energy_data_points_total[-50:]

            page.update()

    page.run_task(update_energy_loop)
    current_view.controls = [overview]
    page.add(current_view)


if __name__ == "__main__":
    ft.app(target=main)
