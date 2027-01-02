package ee.cyber.wallet.util

import io.grpc.okhttp.OkHttpChannelBuilder

/** A release uses the platform trust store only. */
internal fun OkHttpChannelBuilder.trustDevelopmentServers(): OkHttpChannelBuilder = this
