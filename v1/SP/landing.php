<?php
// DEBUG LOGGING SETUP
$logfile = './debug_log.txt';
function log_msg($msg) {
    global $logfile;
    file_put_contents($logfile, date("[Y-m-d H:i:s] ") . $msg . PHP_EOL, FILE_APPEND);
}

// Temporarily disable JSON headers while debugging (uncomment to view raw output)
// header('Content-Type: application/json');

include_once('settings.php');
include_once('lib.php');

$pid = $_GET['PID'] ?? '';
log_msg("Received request with PID = '$pid'");

 $date = date('Y-m-d');
    $time = date('H:i:s');
    $browser = $_SERVER['HTTP_USER_AGENT'];
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'UNKNOWN';

    $logMessage = "LANDING: [$time] userID=$pid | IP=$ip | browser=$browser\n";

    $logDir = __DIR__ . '/devlog';
    $logFile = "$logDir/devlog-$date.txt";

    // Ensure directory exists
    if (!is_dir($logDir)) {
        mkdir($logDir, 0755, true);
    }

    // Append to today's devlog
    file_put_contents($logFile, $logMessage, FILE_APPEND);


if (empty($pid)) {
    $response = ['status' => 'error', 'message' => 'PID is missing'];
    log_msg("Error: PID is missing");
    echo json_encode($response);
    exit;
}

$dirPath = "./subjects/$pid/";
log_msg("Target directory path: $dirPath");

if (is_dir($dirPath)) {
    if ($pid == 1) {
        $response = ['status' => 'success', 'message' => 'DevMode'];
        log_msg("Dev mode detected for PID 1.");
    } else {
        $response = ['status' => 'error', 'message' => "Directory for PID $pid already exists."];
        log_msg("Directory already exists for PID $pid.");
    }
} else {
    if (mkdir($dirPath, 0777, true)) {
        $response = ['status' => 'success', 'message' => "Directory for PID $pid has been created."];
        log_msg("Successfully created directory for PID $pid.");
    } else {
        $response = ['status' => 'error', 'message' => "Unable to create directory for PID $pid."];
        log_msg("Failed to create directory for PID $pid.");
    }
}

// Output response
echo json_encode($response);

