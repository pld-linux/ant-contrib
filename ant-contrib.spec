%{?use_default_jdk:%use_default_jdk 8}

#
# Conditional build:
%bcond_without	javadoc		# don't build javadoc
%bcond_with	tests		# unit tests (upstream suite fails: bcel 5.2, relentless/outofdate missing from antlib.xml)

%define		subver	b3
%define		rel		1
Summary:	Collection of tasks for Ant
Name:		ant-contrib
Version:	1.0
Release:	0.%{subver}.%{rel}
License:	ASL 2.0
Group:		Development/Libraries
URL:		http://ant-contrib.sourceforge.net/
Source0:	https://downloads.sourceforge.net/project/ant-contrib/ant-contrib/%{version}%{subver}/%{name}-%{version}%{subver}-src.tar.gz
# Source0-md5:	f703cf9eb3e7e908e7d198afe2b92aac
Patch0:		build_xml.patch
BuildRequires:	ant >= 1.6
BuildRequires:	ant-junit >= 1.6.2
BuildRequires:	java-bcel >= 5.0
BuildRequires:	java-commons-codec
BuildRequires:	java-commons-httpclient
BuildRequires:	java-commons-logging
BuildRequires:	java-junit >= 3.8.0
Requires:	jre
%buildrequires_jdk
BuildRequires:	jpackage-utils >= 1.5
BuildRequires:	rpmbuild(macros) >= 1.553
Requires:	ant >= 1.6.2
Requires:	java(jaxp_parser_impl)
Requires:	java-bcel >= 5.0
Requires:	java-commons-codec
Requires:	java-commons-httpclient
Requires:	java-commons-logging
Requires:	java-junit >= 3.8.0
Requires:	jre
BuildArch:	noarch
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
The Ant-Contrib project is a collection of tasks (and at one point
maybe types and other tools) for Apache Ant.

%package javadoc
Summary:	Javadoc for Ant contrib tasks
Group:		Documentation

%description javadoc
API documentation for Ant contrib tasks.

%prep
%setup -q -n %{name}
%patch -P0 -p1

# bundled jars, replaced by system ones below
%{__rm} -r lib/*/jars

%build
for j in bcel commons-httpclient commons-logging commons-codec; do
	ln -s $(find-jar $j) lib/$j.jar
done
ln -s %{_javadir}/ant.jar lib/ant.jar
ln -s %{_javadir}/ant/ant-junit.jar lib/ant-junit.jar
ln -s $(find-jar junit) lib/junit.jar

%ant jar %{?with_javadoc:docs} \
	-Dproject.version=%{version}%{subver}

%if %{with tests}
%ant test
%endif

%install
rm -rf $RPM_BUILD_ROOT

install -d $RPM_BUILD_ROOT%{_javadir}/ant
cp -p target/%{name}.jar $RPM_BUILD_ROOT%{_javadir}/ant/%{name}.jar

%if %{with javadoc}
install -d $RPM_BUILD_ROOT%{_javadocdir}/%{name}-%{version}
cp -pr target/docs/api/* $RPM_BUILD_ROOT%{_javadocdir}/%{name}-%{version}
ln -s %{name}-%{version} $RPM_BUILD_ROOT%{_javadocdir}/%{name}
%endif

install -d $RPM_BUILD_ROOT%{_sysconfdir}/ant.d
echo "ant/ant-contrib bcel commons-codec commons-httpclient commons-logging" > $RPM_BUILD_ROOT%{_sysconfdir}/ant.d/ant-contrib

%clean
rm -rf $RPM_BUILD_ROOT

%post javadoc
ln -nfs %{name}-%{version} %{_javadocdir}/%{name}

%files
%defattr(644,root,root,755)
%doc docs/LICENSE.txt
%doc docs/manual/*
%{_sysconfdir}/ant.d/ant-contrib
%{_javadir}/ant/*.jar

%if %{with javadoc}
%files javadoc
%defattr(644,root,root,755)
%doc %{_javadocdir}/%{name}-%{version}
%doc %{_javadocdir}/%{name}
%endif
