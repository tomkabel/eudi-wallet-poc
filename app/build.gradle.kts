@file:Suppress("UnstableApiUsage")

import com.android.build.api.dsl.VariantDimension
import com.google.protobuf.gradle.GenerateProtoTask
import java.io.FileInputStream
import java.util.Properties

val localProperties = readLocalProperties()

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.protobuf)
    alias(libs.plugins.kotlin.parcelize)
    alias(libs.plugins.android.navigation.safeargs)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.hilt.android)
    alias(libs.plugins.kotlin.ksp)
    alias(libs.plugins.spotless)
    alias(libs.plugins.detekt)
    alias(libs.plugins.compose.compiler)
}

android {
    namespace = "ee.cyber.wallet"
    compileSdk = 35

    // The release variant stays enabled so its code can be compiled and linted (mock-class gate,
    // lint gate). Signing still needs the RELEASE_* properties, so assembleRelease fails without them.
    defaultConfig {
        applicationId = "ee.tomkabel.walletpoc"
        minSdk = 31
        targetSdk = 35
        versionCode = project.properties["BUILD_NUMBER"]?.toString()?.toInt() ?: 9999
        versionName = "0.6.6"
        stringBuildConfig("LONGFELLOW_RUNTIME_ARTIFACT", "multipaz-longfellow:" + libs.versions.multipaz.get())
        val circuitDocument = groovy.json.JsonSlurper().parse(file("../verifier/circuits.json")) as Map<*, *>
        stringBuildConfig("CIRCUIT_LIST_VERSION", circuitDocument["list_version"].toString())
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        vectorDrawables {
            useSupportLibrary = true
        }
        resourceConfigurations += arrayOf("en", "et")
        configureEnvironment(Environment.TEST)
        // E3 (codesec CS-L4 / jvm JVM-L7): build-time digest pin of the bundled LOTL
        // signing-keystore asset. LOTLInitializer refuses to load the keystore (and
        // therefore refuses to sync trust anchors) when the packaged bytes differ from
        // the pinned digest — an attacker swapping the asset in a repackaged APK cannot
        // redirect the wallet's LOTL trust. Update by re-running: sha256sum
        // app/src/main/assets/certs/lotl-keystore.p12
        stringBuildConfig(
            "LOTL_KEYSTORE_SHA256",
            "326d40d1682b48f310ce53ec0b157df6d3516ccc4d3334497303fa58f7944803"
        )
        ndk {
            // multipaz-longfellow ships libzkp.so for these two ABIs only. Other dependencies pull
            // in armeabi-v7a and x86, and installing there would give a wallet that cannot generate
            // a ZK proof at all — so restrict to what the prover supports and keep "installable"
            // and "able to prove" the same thing.
            abiFilters += listOf("arm64-v8a", "x86_64")
        }
    }

    signingConfigs {
        create("release") {
            // Supplied from ~/.gradle/gradle.properties or -P, never from the repo. Unset, the
            // release config stays incomplete and AGP refuses to sign with it.
            storeFile = project.properties["RELEASE_KEYSTORE_FILE"]?.let { file(it) }
            storePassword = project.properties["RELEASE_KEYSTORE_PASSWORD"]?.toString()
            keyAlias = project.properties["RELEASE_SIGN_KEY_ALIAS"]?.toString()
            keyPassword = project.properties["RELEASE_SIGN_KEY_PASSWORD"]?.toString()
        }
        getByName("debug") {
            storeFile = file(project.properties["DEBUG_KEYSTORE_FILE"] ?: "")
            storePassword = project.properties["DEBUG_KEYSTORE_PASSWORD"]?.toString()
            keyAlias = project.properties["DEBUG_SIGN_KEY_ALIAS"]?.toString()
            keyPassword = project.properties["DEBUG_SIGN_KEY_PASSWORD"]?.toString()
        }
    }

    buildTypes {
        release {
            isDebuggable = false
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("release")
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            configureEnvironment(Environment.PROD)
        }
        debug {
            isDefault = false
            isDebuggable = true
            enableUnitTestCoverage = true
            applicationIdSuffix = ".debug"
            signingConfig = signingConfigs.getByName("debug")
            configureEnvironment(Environment.TEST)
        }
        create("local") {
            initWith(buildTypes.getByName("debug"))
            configureEnvironment(Environment.LOCAL)
            boolBuildConfig("DEV", true)
        }
        create("local_mocks") {
            initWith(buildTypes.getByName("debug"))
            isDefault = true
            configureEnvironment(Environment.LOCAL)
            boolBuildConfig("DEV", true)
            boolBuildConfig("USE_MOCKS", true)
        }
    }
    // C11: mock services live in src/local_mocks only; every other build type gets the real
    // bindings from src/real, so no *Mock class is compiled into release, debug or local.
    sourceSets {
        listOf("release", "debug", "local").forEach { getByName(it).kotlin.srcDir("src/real/kotlin") }
        // The trust-all TLS manager for self-signed dev backends; src/release has the no-op.
        listOf("debug", "local", "local_mocks").forEach { getByName(it).kotlin.srcDir("src/debuggable/kotlin") }
    }
    // C14: lint is a security gate. These checks fail the build; findings already in the tree are
    // frozen in lint-baseline.xml, so only new ones fail. CI runs :app:lintRelease.
    lint {
        abortOnError = true
        baseline = file("lint-baseline.xml")
        fatal += setOf(
            "TrustAllX509TrustManager", "BadHostnameVerifier", "SSLCertificateSocketFactoryCreateSocket",
            "SSLCertificateSocketFactoryGetInsecure", "AllowAllHostnameVerifier", "SetJavaScriptEnabled",
            "AddJavascriptInterface", "HardcodedDebugMode", "PackagedPrivateKey", "SecureRandom", "TrulyRandom",
            "UnsafeDynamicallyLoadedCode", "ExportedService", "ExportedReceiver", "ExportedContentProvider",
            "GrantAllUris", "WorldReadableFiles", "WorldWriteableFiles", "UseCheckPermission",
            "UnprotectedSMSBroadcastReceiver", "AllowBackup", "InsecureBaseConfiguration",
            "UnsafeProtectedBroadcastReceiver"
        )
    }
    kotlin {
        kotlinOptions {
            jvmToolchain(17)
            freeCompilerArgs += listOf(
                "-Xjsr305=strict",
//            "-XXLanguage:+ExplicitBackingFields",
//              "-Xdebug", "-Xnoopt",
                "-opt-in=androidx.compose.material3.ExperimentalMaterial3Api",
                "-opt-in=kotlinx.serialization.ExperimentalSerializationApi",
                "-opt-in=kotlinx.coroutines.ExperimentalCoroutinesApi",
                "-opt-in=com.google.accompanist.permissions.ExperimentalPermissionsApi",
                "-opt-in=kotlin.time.ExperimentalTime"
            )
        }
        sourceSets.all {
            languageSettings {
                languageVersion = "2.1"
            }
        }
    }
    testOptions {
        unitTests {
            isReturnDefaultValues = true
        }
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
    composeCompiler {
        enableStrongSkippingMode = true
        includeSourceInformation = true
    }
    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1,DEPENDENCIES,versions/9/OSGI-INF/MANIFEST.MF}"
            // Exclude duplicate files from DSS and JAXB dependencies
            excludes += "/META-INF/sun-jaxb.episode"
            excludes += "/META-INF/LICENSE.md"
            excludes += "/META-INF/NOTICE.md"
        }
    }
}

// Supply-chain pin (devsecops F5): every configuration gets a gradle.lockfile
// verified against the committed checksums, so a transitive bump cannot enter
// the build unnoticed — the resolution fails loudly instead.
dependencyLocking {
    lockAllConfigurations()
}

// C7: ktlint blocks new violations only. Spotless ratchets by git: a file that changed since the
// ref below must be ktlint-clean, an untouched file is not looked at. (Old files hold 33 findings;
// `spotlessApply` on the whole tree would touch 30 files.) The ref is the commit before this gate
// landed; CI needs history for it (fetch-depth: 0). Move it forward only when the tree is clean.
spotless {
    ratchetFrom("1363afd522c7d43d480bf8d86d961b3c722f03d6")
    kotlin {
        target("**/*.kt")
        targetExclude("${layout.buildDirectory}/**/*.kt")
        ktlint(libs.versions.ktlint.get())
        trimTrailingWhitespace()
        endWithNewline()
    }
    kotlinGradle {
        ktlint(libs.versions.ktlint.get())
    }
}

// C7: detekt with the default rules; what it finds today is frozen in detekt-baseline.xml, so only
// new findings fail `./gradlew :app:detekt`. Regenerate with `:app:detektBaseline` only to pay a
// finding down (the file must shrink in review).
detekt {
    buildUponDefaultConfig = true
    config.setFrom("detekt.yml")
    baseline = file("detekt-baseline.xml")
    source.setFrom("src/main/kotlin", "src/local_mocks/kotlin", "src/real/kotlin", "src/debuggable/kotlin", "src/release/kotlin", "src/test/kotlin", "src/testLocal_mocks/kotlin")
    parallel = true
}

// Setup protobuf configuration, generating lite Java and Kotlin classes
protobuf {
    protoc {
        artifact = libs.protobuf.protoc.get().toString()
    }
    plugins {
        create("java") {
            artifact = libs.grpc.protoc.gen.grpc.java.get().toString()
        }
        create("grpc") {
            artifact = libs.grpc.protoc.gen.grpc.java.get().toString()
        }
        create("grpckt") {
            artifact = libs.grpc.protoc.gen.grpc.kotlin.get().toString() + ":jdk8@jar"
        }
    }
    generateProtoTasks {
        all().forEach {
            it.plugins {
                create("java") {
                    option("lite")
                }
                create("grpc") {
                    option("lite")
                }
                create("grpckt") {
                    option("lite")
                }
            }
            it.builtins {
                create("kotlin") {
                    option("lite")
                }
            }
        }
    }
}

// https://github.com/google/ksp/issues/1590
androidComponents {
    onVariants(selector().all()) { variant ->
        afterEvaluate {
            val protoTask =
                project.tasks.getByName("generate" + variant.name.replaceFirstChar { it.uppercaseChar() } + "Proto") as GenerateProtoTask
            val kspTask = project.tasks.getByName("ksp" + variant.name.replaceFirstChar { it.uppercaseChar() } + "Kotlin")
            kspTask.dependsOn(protoTask)
            project.extensions.configure<org.jetbrains.kotlin.gradle.dsl.KotlinProjectExtension>("kotlin") {
                sourceSets.getByName(variant.name) {
                    kotlin.srcDir(protoTask.outputBaseDir)
                }
            }
        }
    }
}

// cose-java (also reached through waltid-mdoc-credentials-jvm, where per-dependency excludes
// do not follow the KMP redirect) drags in BouncyCastle lts8on, which duplicates jdk18on's classes.
configurations.configureEach {
    exclude(group = "org.bouncycastle", module = "bcprov-lts8on")
    exclude(group = "org.bouncycastle", module = "bcpkix-lts8on")
    exclude(group = "org.bouncycastle", module = "bcutil-lts8on")
}

dependencies {
    // Bouncy Castle
    implementation(libs.bcprov.jdk18on)
    implementation(libs.bcpkix.jdk18on)

    // Compose
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.graphics)
    implementation(libs.compose.ui.tooling.preview)

    // Material
    implementation(libs.compose.material3)
    implementation(libs.compose.material.icons.extended)

    // ProtoBuf
    implementation(libs.grpc.okhttp)
    implementation(libs.grpc.stub)
    implementation(libs.grpc.protobuf.lite)
    implementation(libs.grpc.kotlin.stub)
    implementation(libs.protobuf.kotlin.lite)

    // AndroidX
    implementation(libs.androidx.appcompat)
    implementation(libs.androidx.core)
    implementation(libs.androidx.core.splashscreen)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.datastore.core)
    implementation(libs.androidx.camera.camera2)
    implementation(libs.androidx.camera.view)
    implementation(libs.androidx.camera.lifecycle)
    implementation(libs.mlkit.barcode)

    // Digital Credentials API
    implementation(libs.androidx.credentials)
    implementation(libs.androidx.credentials.play)
    implementation(libs.androidx.registry.digitalcredentials.mdoc)
    implementation(libs.androidx.registry.digitalcredentials.openid)
    implementation(libs.androidx.registry.provider)
    implementation(libs.play.services.identity.credentials)
    implementation(libs.androidx.registry.provider.play.services)

    implementation(libs.cose.java)
    implementation(libs.waltid.mdoc.credentials)

    // Ktor
    implementation(libs.ktor.client.core)
    implementation(libs.ktor.client.android)
    implementation(libs.ktor.client.content.negotiation)
    implementation(libs.ktor.serialization.kotlinx.json)
    implementation(libs.ktor.client.logging)

    // Accompanist
    implementation(libs.accompanist.permissions)

    // AndroidX Room
    implementation(libs.bundles.androidx.room)
    ksp(libs.androidx.room.compiler)

    // KotlinX
    implementation(libs.kotlinx.datetime)

    // Hilt
    implementation(libs.hilt.android)
    ksp(libs.hilt.android.compiler)

    // Navigation
    implementation(libs.androidx.navigation.runtime.ktx)
    implementation(libs.androidx.navigation.compose)
    implementation(libs.androidx.hilt.navigation.compose)

    // Logging
    implementation(libs.slf4j.android)
    implementation(libs.slf4j.simple)

    // EUDIW
    implementation(libs.eudi.openid4vp)
    implementation(libs.eudi.prex)
    implementation(libs.eudi.openid4vci)
    implementation(libs.eudi.sdjwt)
    implementation(libs.eudi.iso18013.data.transfer)
    implementation(libs.eudi.document.manager)

    // Longfellow ZK prover: bundles libzkp.so (arm64-v8a, x86_64) and the pre-built circuits
    implementation(libs.multipaz.longfellow)

    // Hardware-backed device keys (AndroidKeystoreSecureArea) are used directly, not only transitively
    implementation(libs.multipaz.android)

    // multipaz-longfellow needs a newer multipaz than eudi-iso18013-data-transfer pins. Constrain
    // the multipaz artifacts it pulls in transitively so core and -android stay on one version.
    constraints {
        implementation(libs.multipaz.core)
        implementation(libs.multipaz.android)
        implementation(libs.multipaz.android.legacy)
    }

    implementation(libs.zxing.core)
    implementation(libs.jackson.databind)

    // Arrow for functional programming
    implementation(libs.arrow.core)
    implementation(libs.arrow.fx.coroutines)

    // DSS Android for LOTL certificate fetching (Android-compatible fork)
    // Exclude old Bouncy Castle jdk15on - we use jdk18on
    implementation(libs.dss.service) {
        exclude(group = "org.bouncycastle")
    }
    implementation(libs.dss.tsl.validation) {
        exclude(group = "org.bouncycastle")
    }
    implementation(libs.dss.utils.google.guava) {
        exclude(group = "org.bouncycastle")
    }
    implementation(libs.jackson.module.kotlin)
    implementation(libs.sha2)

    // Local Testing
    testImplementation(libs.kotlin.test)
    testImplementation(libs.kotlinx.coroutines.test)
    testRuntimeOnly(libs.slf4j.simple) {
        exclude(
            group = libs.slf4j.android.get().group,
            module = libs.slf4j.android.get().module.name
        )
    }

    // Dev tools
    debugImplementation(libs.compose.ui.tooling)
    debugRuntimeOnly(libs.compose.ui.test.manifest)
}

ksp {
    // The schemas directory contains a schema file for each version of the Room database.
    // This is required to enable Room auto migrations.
    // See https://developer.android.com/reference/kotlin/androidx/room/AutoMigration.
    arg(RoomSchemaArgProvider(File(projectDir, "schemas")))
}

/**
 * https://issuetracker.google.com/issues/132245929
 * [Export schemas](https://developer.android.com/training/data-storage/room/migrating-db-versions#export-schemas)
 */
class RoomSchemaArgProvider(
    @get:InputDirectory
    @get:PathSensitive(PathSensitivity.RELATIVE)
    val schemaDir: File
) : CommandLineArgumentProvider {
    override fun asArguments() = listOf("room.schemaLocation=${schemaDir.path}")
}

fun VariantDimension.configureEnvironment(env: Environment) {
    stringBuildConfig("CLIENT_USER_AGENT", "ee.cyber.wallet")

    when (env) {
        Environment.LOCAL -> "http://localhost:6565"
        Environment.TEST -> "https://eudi-wallet-provider.example.com"
        Environment.PROD -> "https://eudi-wallet-provider.example.com"
    }.also { stringBuildConfig("WALLET_PROVIDER_RPC_URL", it) }

    when (env) {
        Environment.LOCAL -> "http://localhost:4200"
        Environment.TEST -> "https://eudi-issuer.example.com"
        Environment.PROD -> "https://eudi-issuer.example.com"
    }.also { stringBuildConfig("PID_PROVIDER_URL", it) }

    when (env) {
        Environment.LOCAL -> "http://localhost:6543"
        Environment.TEST -> "https://eudi-issuer.example.com"
        Environment.PROD -> "https://eudi-issuer.example.com"
    }.also { stringBuildConfig("PID_PROVIDER_RPC_URL", it) }

    when (env) {
        Environment.LOCAL -> "https://localhost:13443"
        Environment.TEST -> "https://eudi-issuer-01.example.com"
        Environment.PROD -> "https://eudi-issuer-01.example.com"
    }.also { stringBuildConfig("ISSUER_URL", it) }

    when (env) {
        Environment.LOCAL -> "eudi-wallet.localhost"
        Environment.TEST -> "eudi-wallet.localhost"
        Environment.PROD -> "eudi-wallet.localhost"
    }.also { stringBuildConfig("CLIENT_ID", it) }

    val schema = "haip://"
    stringBuildConfig("DEEP_LINK_SCHEMA", schema)
    stringBuildConfig("PRESENTATION_REDIRECT_URI", "${schema}present")
    stringBuildConfig("ISSUE_REDIRECT_URI", "${schema}issue")
    stringBuildConfig("PID_REDIRECT_URI", "${schema}pid")

    when (env) {
        Environment.PROD -> ClientLogLevels.NONE
        else -> ClientLogLevels.ALL
    }.also { clientLogLevelConfig(it) }

    intBuildConfig("CLIENT_CONNECT_TIMEOUT_SECONDS", 10)
    intBuildConfig("CLIENT_READ_TIMEOUT_SECONDS", 60)
    intBuildConfig("CLIENT_WRITE_TIMEOUT_SECONDS", 30)

    // LOTL (List of Trusted Lists) configuration
    boolBuildConfig("LOTL_ENABLED", true)
    when (env) {
        Environment.LOCAL -> "https://trustedlist.serviceproviders.eudiw.dev/LOTL/01.xml"
        Environment.TEST -> "https://trustedlist.serviceproviders.eudiw.dev/LOTL/01.xml"
        Environment.PROD -> "https://ec.europa.eu/tools/lotl/eu-lotl.xml"
    }.also { stringBuildConfig("LOTL_LOCATION", it) }
    stringBuildConfig("LOTL_SERVICE_TYPE_IDENTIFIER", "http://uri.etsi.org/Svc/Svctype/CA/RPaccess")
    boolBuildConfig("LOTL_ENABLED", true)
    boolBuildConfig("USE_MOCKS", false)
}

enum class ClientLogLevels {
    ALL, HEADERS, BODY, INFO, NONE
}

fun VariantDimension.clientLogLevelConfig(level: ClientLogLevels) {
    stringBuildConfig("CLIENT_LOG_LEVEL", level.name)
}

enum class Environment {
    LOCAL, TEST, PROD
}

object BuildConfigTypes {
    const val BOOLEAN = "boolean"
    const val STRING = "String"
    const val INT = "int"
}

object BuildConfigValues {
    const val TRUE = "true"
    const val FALSE = "false"
}

fun VariantDimension.boolBuildConfig(name: String, value: Boolean) {
    buildConfigField(BuildConfigTypes.BOOLEAN, name, if (value) BuildConfigValues.TRUE else BuildConfigValues.FALSE)
}

fun VariantDimension.intBuildConfig(name: String, value: Int) {
    buildConfigField(BuildConfigTypes.INT, name, value.toString())
}

fun VariantDimension.stringBuildConfig(name: String, value: String) {
    buildConfigField(BuildConfigTypes.STRING, name, value.quoted())
}

fun String.quoted(): String = "\"$this\""

fun readLocalProperties(): Properties =
    Properties().apply {
        val file = file("../local.properties")
        if (file.exists()) {
            load(FileInputStream(file))
        }
    }

// PKI plan NEW-S1-2: the certificate algorithm policy is one file, embedded by the Go verifier and
// packaged here as the Java resource `algorithms.json`, so both engines refuse the same algorithms.
android.sourceSets.getByName("main").resources.srcDir("../verifier/go/internal/algpolicy/policy")

// The local_mocks issuer keystores are not tracked (a private key in a public repo). tools/gen-mock-keys.sh
// mints them, plus the throwaway IACA root they chain to, into the gitignored src/local_mocks/assets/keys.
// It is a no-op once they exist; `make keys` runs the same script by hand.
val generateMockKeys by tasks.registering(Exec::class) {
    commandLine("bash", "$rootDir/tools/gen-mock-keys.sh")
    environment("KEYTOOL", File(System.getProperty("java.home"), "bin/keytool").path)
}
tasks.matching { it.name.startsWith("merge") && it.name.contains("Local_mocks") && it.name.endsWith("Assets") }
    .configureEach { dependsOn(generateMockKeys) }

// C9: `debug` is built for the TEST environment, whose hosts are placeholders (*.example.com), so
// an app installed from it passes PIN entry and then fails onboarding. `local_mocks` is the
// development variant (isDefault above). The check hangs off preDebugBuild, so every debug task
// (assemble, install, unit test) stops here instead of producing an app that cannot onboard.
// release also carries example.com hosts, but it is never installed for development.
val failOnPlaceholderHosts by tasks.registering {
    group = "verification"
    description = "Fails the debug variant while its BuildConfig hosts are *.example.com placeholders."
    doLast {
        val placeholders = android.buildTypes.getByName("debug").buildConfigFields
            .filterValues { it.value.toString().contains(".example.com") }
            .map { (name, field) -> "$name = ${field.value}" }
        if (placeholders.isNotEmpty()) {
            throw GradleException(
                "The debug variant points at placeholder hosts, so onboarding fails after PIN entry:\n  " +
                    placeholders.joinToString("\n  ") +
                    "\nBuild and install the local_mocks variant instead: ./gradlew :app:installLocal_mocks"
            )
        }
    }
}
tasks.matching { it.name == "preDebugBuild" }.configureEach { dependsOn(failOnPlaceholderHosts) }

// ADR-006: package the exact verifier document and public pin as generated resources.
val generateCircuitRegistry by tasks.registering(Copy::class) {
    from(rootProject.file("verifier/circuits.json"), rootProject.file("verifier/go/circuits/pinned-key.json"))
    into(layout.buildDirectory.dir("generated/circuitRegistry/circuit-registry"))
}
android.sourceSets.getByName("main").resources.srcDir(layout.buildDirectory.dir("generated/circuitRegistry"))
tasks.named("preBuild").configure { dependsOn(generateCircuitRegistry) }
