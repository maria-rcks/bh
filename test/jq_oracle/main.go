// Answers `filter NUL json NUL` cases with the jq gh uses, for comparing with ours.
// "=" output, then "\x01" and the error that ended it, "#" the filter doesn't compile.
package main

import (
	"bytes"
	"io"
	"os"
	"strings"

	"github.com/cli/go-gh/v2/pkg/jq"
	"github.com/itchyny/gojq"
)

func main() {
	in, _ := io.ReadAll(os.Stdin)
	parts := bytes.Split(in, []byte{0})
	var out bytes.Buffer
	for i := 0; i+1 < len(parts); i += 2 {
		f := string(parts[i])
		q, err := gojq.Parse(f)
		if err == nil {
			_, err = gojq.Compile(q)
		}
		if err != nil {
			out.WriteString("#\x00")
			continue
		}
		var o strings.Builder
		if err := jq.Evaluate(bytes.NewReader(parts[i+1]), &o, f); err != nil {
			out.WriteString("=" + o.String() + "\x01" + err.Error() + "\x00")
			continue
		}
		out.WriteString("=" + o.String() + "\x00")
	}
	os.Stdout.Write(out.Bytes())
}
