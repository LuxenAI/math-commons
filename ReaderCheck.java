import com.google.zxing.qrcode.decoder.Decoder;
import java.io.*;
import java.util.Base64;
import static java.nio.charset.StandardCharsets.UTF_8;
class ReaderCheck {
    public static void main(String[] args) throws Exception {
        var in = new BufferedReader(new InputStreamReader(System.in, UTF_8));
        for (String line; (line = in.readLine()) != null; ) {
            int n = (int)Math.sqrt(line.length());
            boolean[][] grid = new boolean[n][n];
            for (int i = 0; i < line.length(); i++) grid[i/n][i%n] = line.charAt(i)=='1';
            try {
                var read = new Decoder().decode(grid);
                System.out.println(read.getECLevel()+" "+Base64.getEncoder().encodeToString(read.getText().getBytes(UTF_8)));
            } catch (Exception ex) {
                System.out.println(ex.getClass().getSimpleName());
            }
        }
    }
}
