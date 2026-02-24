FROM eclipse-temurin:8-jre-jammy

ENV HIVE_HOME=/opt/hive
ENV HADOOP_HOME=/opt/hadoop
ENV HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop
ENV PATH=$HIVE_HOME/bin:$HADOOP_HOME/bin:$PATH


RUN apt-get update && \
    apt-get install -y procps netcat wget && \
    rm -rf /var/lib/apt/lists/*

# Copia o Hive já baixado
COPY hive/apache-hive-3.1.3-bin /opt/hive


# Hadoop minimal (client only)
COPY hadoop/hadoop-3.3.6 /opt/hadoop

# JDBC Postgres (esse download costuma passar; se não, mesma estratégia)
RUN wget https://jdbc.postgresql.org/download/postgresql-42.7.3.jar \
    -O ${HIVE_HOME}/lib/postgresql.jar

RUN apt-get update && apt-get install -y postgresql-client    

# S3A support
RUN wget https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.6/hadoop-aws-3.3.6.jar && \
    wget https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar && \
    mv hadoop-aws-3.3.6.jar /opt/hadoop/share/hadoop/common/lib/ && \
    mv aws-java-sdk-bundle-1.12.262.jar /opt/hadoop/share/hadoop/common/lib/    

COPY config/hive-site.xml ${HIVE_HOME}/conf/hive-site.xml
COPY config/core-site.xml ${HIVE_HOME}/conf/core-site.xml

COPY wait-for-postgres.sh /wait-for-postgres.sh
RUN sed -i 's/\r$//' /wait-for-postgres.sh && \
    chmod +x /wait-for-postgres.sh

EXPOSE 9083

CMD ["hive", "--service", "metastore"]