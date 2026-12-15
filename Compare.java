import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.function.BiPredicate;
import com.google.zxing.EncodeHintType;
import com.google.zxing.qrcode.encoder.Encoder;
import com.google.zxing.qrcode.decoder.ErrorCorrectionLevel;
import io.nayuki.qrcodegen.QrCode;
import io.nayuki.qrcodegen.QrSegmentAdvanced;

class Compare {
    static void print(int size, BiPredicate<Integer, Integer> pixel) {
        System.out.println(size);
        for (int y=0; y<size; y++) {
            var line=new StringBuilder();
            for (int x=0; x<size; x++) line.append(pixel.test(x,y)?'1':'0');
            System.out.println(line);
        }
    }

    public static void main(String[] args) throws Exception {
        String input=new String(System.in.readAllBytes(), StandardCharsets.UTF_8);
        var matrix=Encoder.encode(input, ErrorCorrectionLevel.Q,
                Map.of(EncodeHintType.QR_COMPACT, true)).getMatrix();
        print(matrix.getWidth(),(x,y)->matrix.get(x,y)==1);
        var segments=QrSegmentAdvanced.makeSegmentsOptimally(input, QrCode.Ecc.QUARTILE,1,40);
        var qr=QrCode.encodeSegments(segments,QrCode.Ecc.QUARTILE,1,40,-1,false);
        print(qr.size,qr::getModule);
    }
}
