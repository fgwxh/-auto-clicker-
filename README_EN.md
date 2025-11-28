# Smart Auto Clicker

A simple and easy-to-use Windows auto-clicking tool that helps you automate repetitive mouse clicking operations.

* [中文版](README.md)
* [中文使用说明书](使用说明书.txt)

## Features

- **Intuitive Interface**: Clean and clear user interface, easy to operate
- **Flexible Position Selection**: Real-time position display for 10 seconds, click on target position to complete selection
- **Adjustable Click Frequency**: Support for millisecond precision click interval settings
- **Left/Right Button Selection**: Can choose to use mouse left or right button for clicking
- **Real-time Coordinate Monitoring**: Intuitively displays current mouse coordinates and selected coordinates
- **Emergency Stop**: Press ESC key at any time to stop clicking operation
- **Automatic Configuration Saving**: Key bindings and position settings are automatically saved and restored at next startup
- **Side-by-Side Command Window**: The displayed command window automatically arranges side by side with the main program window for easy log viewing

## Installation Methods

### Method 1: Direct Use of Executable File
1. Download the latest release version
2. Extract the compressed package
3. Double-click `AutoClicker.exe` to run the program

### Method 2: Run from Source Code
1. Ensure Python 3.6+ is installed
2. Clone or download this project
3. Install dependency packages:
   ```
   pip install -r requirements.txt
   ```
4. Run the program:
   ```
   python dianjiqi.py
   ```

## Usage Guide

1. **Select Click Position**:
   - Click the "Select Position" button
   - Mouse pointer position will be displayed in real-time (valid for 10 seconds)
   - Move mouse to target position, click left button to complete selection
   - Press ESC key to cancel selection

2. **Set Click Parameters**:
   - Set click interval (milliseconds) via slider or input box
   - Optional: Check "Use right button click"

3. **Control Clicking**:
   - Click "Start Clicking" button to start auto-clicking
   - Click "Pause" button to pause/resume clicking
   - Click "Stop" button or press ESC key to stop clicking

## Notes

- Please do not abuse this tool in games or applications that require manual operation to avoid violating relevant regulations
- Excessively fast click frequency may cause system response slowdown, please adjust according to actual situation
- If you encounter any problems during use, please try restarting the program first

## Legal Disclaimer

**Usage Restrictions and Disclaimer**

1. **Personal Development and Learning Use Only**: This tool is intended solely for personal development, testing, and learning purposes. Commercial use or any illegal activities are strictly prohibited.

2. **Prohibition of Illegal Use**: It is strictly forbidden to use this tool for any activities that violate laws, regulations, game rules, service terms, or moral standards, including but not limited to:
   - Automated scripts or cheating in online games
   - Unauthorized website access or data scraping
   - Interfering with others' normal use of computers or network services
   - Any form of malware or virus distribution

3. **User Responsibility**: All consequences arising from the use of this tool shall be borne by the user. The author assumes no direct or indirect responsibility.

4. **Intellectual Property Protection**: All code, documentation, and resources of this tool are protected by intellectual property laws. Without authorization, reproduction, modification, distribution, or commercial use is prohibited.

5. **Risk Warning**: Auto-clicking tools may be falsely reported as malicious programs by some security software. Please assess the risks before use.

6. **Compliance Use**: Users are responsible for ensuring that their use complies with the laws and regulations of their region and the service terms of relevant platforms.

**By using this tool, you agree to comply with all the above terms and conditions.**

## Avoiding Antivirus False Positives

This program has been optimized to remove features that might be mistaken as suspicious by antivirus software, but due to the nature of auto-clicking tools, it may still be detected by some security software. Here are some suggestions:

1. **Add to Whitelist**: When running for the first time, it is recommended to add the program to the trust list of your antivirus software
2. **Run from Source Code**: If the executable file is blocked, you can try running the program from source code
3. **Turn Off Real-time Monitoring**: Temporarily turn off the real-time monitoring function of your antivirus software before running the program
4. **Use Administrator Privileges**: In some cases, running the program with administrator privileges can avoid permission-related false positives
5. **Reduce Click Frequency**: Avoid setting excessively fast click frequencies, which can not only reduce system resource usage but also lower the risk of detection

This program does not contain any malicious code, all operations are performed locally, and it does not collect user data or connect to external servers.

## Quick Start Guide

To help new users quickly use this program:

1. Ensure Python 3.6 or higher is installed
2. After downloading the project, directly run the following command to install all necessary dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the program:
   ```
   python dianjiqi.py
   ```

The program has cleaned all log files, and new logs will be automatically generated during the first run to ensure you get the cleanest user experience.

## License

MIT License