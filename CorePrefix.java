import com.google.zxing.common.DecoderResult;
import com.google.zxing.qrcode.decoder.ErrorCorrectionLevel;
import com.google.zxing.qrcode.decoder.Version;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.Base64;
import java.util.Map;
import static java.nio.charset.StandardCharsets.UTF_8;

/** Run the same QR bit parser as the reader, stopping at the first forced block. */
class CorePrefix {
    public static void main(String[] args) throws Exception {
        var type = Class.forName("com.google.zxing.qrcode.decoder.DecodedBitStreamParser");
        var decode = type.getDeclaredMethod("decode", byte[].class, Version.class,
                                            ErrorCorrectionLevel.class, Map.class);
        decode.setAccessible(true);
        var input = new BufferedReader(new InputStreamReader(System.in, UTF_8));
        for (String line; (line = input.readLine()) != null; ) {
            String[] fields = line.split(" ");
            var v = Version.getVersionForNumber(Integer.parseInt(fields[0]));
            byte[] bytes = Base64.getDecoder().decode(fields[1]);
            var result = (DecoderResult) decode.invoke(null, bytes, v, ErrorCorrectionLevel.L, null);
            System.out.println(Base64.getEncoder().encodeToString(result.getText().getBytes(UTF_8)));
        }
    }
}
