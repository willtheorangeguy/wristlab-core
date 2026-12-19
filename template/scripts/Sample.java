import java.nio.file.Files;
import java.nio.file.Path;

class Sample {
    public static void main(String[] args) throws Exception {
        byte[] settings = ConfigureTwoFAuth.settings(Path.of(args[0]),
                "https://wristlab.example.com", "Example", "EXAMPLE-ONLY".toCharArray());
        Files.write(Path.of(args[1]), settings);
    }
}
