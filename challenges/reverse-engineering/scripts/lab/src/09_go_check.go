package main

// Go crackme. Go binaries are static, keep symbol names (main.*), and store strings without a NUL terminator,
// so `strings` shows them glued together. The expected flag only exists after decode() runs.

import (
	"bufio"
	"fmt"
	"os"
	"strings"
)

var enc = [...]byte{@ENC@}

func decode() string {
	out := make([]byte, len(enc))
	for i, b := range enc {
		out[i] = b ^ byte(0x20+i*7)
	}
	return string(out)
}

func main() {
	fmt.Print("Flag: ")
	line, _ := bufio.NewReader(os.Stdin).ReadString('\n')
	if strings.TrimSpace(line) == decode() {
		fmt.Println("Correct!")
	} else {
		fmt.Println("Nope.")
	}
}
