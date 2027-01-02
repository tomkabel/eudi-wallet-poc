package ee.cyber.wallet.util

import android.content.Context
import androidx.annotation.RawRes
import ee.cyber.wallet.BuildConfig
import io.grpc.okhttp.OkHttpChannelBuilder
import java.net.URI
import java.security.cert.CertificateFactory
import java.security.cert.X509Certificate

@JvmSynthetic
internal fun Context.getCertificates(
    @RawRes resId: Int
): List<X509Certificate> =
    resources.openRawResource(resId).use {
        CertificateFactory.getInstance("X509")
            .generateCertificates(it).map { cert -> cert as X509Certificate }
    }

/**
 * TLS for https; plaintext only for a debug build talking to a loopback host (the `local`
 * build types, via adb reverse). Anything else — e.g. a release build whose RPC URL was
 * misconfigured to http — is refused rather than sending wallet credentials in the clear.
 */
internal fun OkHttpChannelBuilder.useTransportFor(uri: URI): OkHttpChannelBuilder = when {
    uri.scheme == "https" -> useTransportSecurityForBuild()
    BuildConfig.DEBUG && uri.host in setOf("localhost", "127.0.0.1", "::1") -> usePlaintext()
    else -> throw IllegalStateException("Refusing plaintext gRPC to $uri: https required")
}

/**
 * TLS for the backend RPC channels. [trustDevelopmentServers] comes from src/debuggable in
 * debuggable builds (self-signed dev backends) and is a no-op from src/release in a release,
 * so the trust-all manager is not compiled into what ships.
 */
internal fun OkHttpChannelBuilder.useTransportSecurityForBuild(): OkHttpChannelBuilder =
    useTransportSecurity().trustDevelopmentServers()
