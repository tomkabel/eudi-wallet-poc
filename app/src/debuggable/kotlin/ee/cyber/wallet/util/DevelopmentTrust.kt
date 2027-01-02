package ee.cyber.wallet.util

import io.grpc.okhttp.OkHttpChannelBuilder
import org.slf4j.LoggerFactory
import java.security.cert.X509Certificate
import javax.net.ssl.SSLContext
import javax.net.ssl.X509TrustManager

private class TrustAllX509TrustManager : X509TrustManager {
    override fun checkClientTrusted(chain: Array<X509Certificate>, authType: String) {}
    override fun checkServerTrusted(chain: Array<X509Certificate>, authType: String) {}
    override fun getAcceptedIssuers(): Array<X509Certificate> = arrayOf()
}

/** Debuggable builds trust any server certificate so the self-signed dev backends work. */
internal fun OkHttpChannelBuilder.trustDevelopmentServers(): OkHttpChannelBuilder {
    LoggerFactory.getLogger("Certificates").warn("Using unsafe trust manager for development")
    val sslContext = SSLContext.getInstance("TLS").apply {
        init(null, arrayOf(TrustAllX509TrustManager()), null)
    }
    return sslSocketFactory(sslContext.socketFactory)
}
