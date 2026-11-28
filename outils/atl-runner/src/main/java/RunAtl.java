import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;

import org.eclipse.core.runtime.NullProgressMonitor;
import org.eclipse.emf.common.util.URI;
import org.eclipse.emf.ecore.EObject;
import org.eclipse.emf.ecore.EPackage;
import org.eclipse.emf.ecore.resource.Resource;
import org.eclipse.emf.ecore.resource.ResourceSet;
import org.eclipse.emf.ecore.resource.impl.ResourceSetImpl;
import org.eclipse.emf.ecore.xmi.XMLResource;
import org.eclipse.emf.ecore.xmi.impl.EcoreResourceFactoryImpl;
import org.eclipse.emf.ecore.xmi.impl.XMIResourceFactoryImpl;
import org.eclipse.m2m.atl.core.IModel;
import org.eclipse.m2m.atl.core.IReferenceModel;
import org.eclipse.m2m.atl.core.emf.EMFExtractor;
import org.eclipse.m2m.atl.core.emf.EMFInjector;
import org.eclipse.m2m.atl.core.emf.EMFModelFactory;
import org.eclipse.m2m.atl.core.launch.ILauncher;
import org.eclipse.m2m.atl.engine.compiler.AtlCompiler;
import org.eclipse.m2m.atl.engine.emfvm.launch.EMFVMLauncher;

/**
 * Compile privacy2backlog.atl (compilateur ATL2006) puis l'exécute sur la
 * machine virtuelle EMFVM, hors Eclipse.
 *
 * Usage : RunAtl transfo.atl privacy.ecore userstories.ecore in.xmi out.xmi
 */
public class RunAtl {

    public static void main(String[] args) throws Exception {
        File atl = new File(args[0]);
        File privacyEcore = new File(args[1]);
        File usEcore = new File(args[2]);
        File inXmi = new File(args[3]);
        File outXmi = new File(args[4]);

        Resource.Factory.Registry.INSTANCE.getExtensionToFactoryMap().put("ecore", new EcoreResourceFactoryImpl());
        Resource.Factory.Registry.INSTANCE.getExtensionToFactoryMap().put("xmi", new XMIResourceFactoryImpl());
        // Les nsURI doivent être connus pour charger biblioville.xmi
        registerPackage(privacyEcore);
        registerPackage(usEcore);

        // 1. Compilation ATL -> ASM
        File asm = new File(atl.getParentFile(), atl.getName().replace(".atl", ".asm"));
        try (Reader r = new InputStreamReader(new FileInputStream(atl), StandardCharsets.UTF_8)) {
            EObject[] problems = AtlCompiler.getCompiler("atl2006").compileWithProblemModel(r, asm.getPath());
            boolean error = false;
            for (EObject p : problems) {
                String severity = String.valueOf(p.eGet(p.eClass().getEStructuralFeature("severity")));
                System.out.println("[compilation] " + severity + " : "
                        + p.eGet(p.eClass().getEStructuralFeature("description"))
                        + " @ " + p.eGet(p.eClass().getEStructuralFeature("location")));
                error |= "error".equals(severity);
            }
            if (error) {
                System.exit(1);
            }
        }
        System.out.println("[compilation] OK -> " + asm.getName());
        fixAsmEncodingHeader(asm);

        // 2. Chargement des métamodèles et du modèle source
        EMFModelFactory factory = new EMFModelFactory();
        EMFInjector injector = new EMFInjector();
        IReferenceModel privacyMM = factory.newReferenceModel();
        injector.inject(privacyMM, fileUri(privacyEcore));
        IReferenceModel usMM = factory.newReferenceModel();
        injector.inject(usMM, fileUri(usEcore));
        IModel in = factory.newModel(privacyMM);
        injector.inject(in, fileUri(inXmi));
        IModel out = factory.newModel(usMM);

        // 3. Exécution
        ILauncher launcher = new EMFVMLauncher();
        launcher.initialize(new HashMap<String, Object>());
        launcher.addInModel(in, "IN", "Privacy");
        launcher.addOutModel(out, "OUT", "US");
        Map<String, Object> options = new HashMap<>();
        options.put("allowInterModelReferences", "false");
        try (InputStream module = new FileInputStream(asm)) {
            launcher.launch(ILauncher.RUN_MODE, new NullProgressMonitor(), options, module);
        }

        // 4. Sauvegarde du modèle cible (en UTF-8, comme les modèles sources)
        Map<String, Object> saveOptions = new HashMap<>();
        saveOptions.put(XMLResource.OPTION_ENCODING, "UTF-8");
        new EMFExtractor().extract(out, fileUri(outXmi), saveOptions);
        System.out.println("[execution] OK -> " + outXmi.getPath());
    }

    /**
     * ATL 4.9 écrit le .asm avec le jeu de caractères par défaut de la JVM
     * (UTF-8 depuis Java 18, JEP 400) mais déclare ISO-8859-1 dans l'en-tête :
     * les accents seraient relus doublement encodés. On aligne l'en-tête sur
     * l'encodage réellement utilisé.
     */
    private static void fixAsmEncodingHeader(File asm) throws java.io.IOException {
        java.nio.file.Path p = asm.toPath();
        String content = new String(java.nio.file.Files.readAllBytes(p), java.nio.charset.Charset.defaultCharset());
        content = content.replaceFirst("encoding = 'ISO-8859-1'",
                "encoding = '" + java.nio.charset.Charset.defaultCharset().name() + "'");
        java.nio.file.Files.write(p, content.getBytes(java.nio.charset.Charset.defaultCharset()));
    }

    private static void registerPackage(File ecore) {
        ResourceSet rs = new ResourceSetImpl();
        Resource res = rs.getResource(URI.createFileURI(ecore.getAbsolutePath()), true);
        EPackage pkg = (EPackage) res.getContents().get(0);
        EPackage.Registry.INSTANCE.put(pkg.getNsURI(), pkg);
    }

    private static String fileUri(File f) {
        return URI.createFileURI(f.getAbsolutePath()).toString();
    }
}
