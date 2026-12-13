<?php
echo "Current user: " . exec('whoami') . "\n<br>";

$test_file = './subjects/test_write.txt';
if (file_put_contents($test_file, 'test')) {
    echo "Write to subjects/ successful\n<br>";
    unlink($test_file);
} else {
    echo "Write to subjects/ failed\n<br>";
}

$test_file2 = './devlog/test_write.txt';
if (file_put_contents($test_file2, 'test')) {
    echo "Write to devlog/ successful\n<br>";
    unlink($test_file2);
} else {
    echo "Write to devlog/ failed\n<br>";
}

echo "Directory permissions:\n<br>";
echo "subjects: " . substr(sprintf('%o', fileperms('./subjects/')), -4) . "\n<br>";
echo "devlog: " . substr(sprintf('%o', fileperms('./devlog/')), -4) . "\n<br>";
?>
