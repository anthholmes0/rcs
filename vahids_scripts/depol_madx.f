      PROGRAM DEPOL
C COMPUTES DEPOLARIZATION FOURIER COMPONENT FOR OUTPUT OF A SYNCH CYC OR
C FXPT OR MAD TWISS INSTRUCTION
C INPUT:
C 1         11        21        31       41   46   51
c Name of run         G         E        NP   Ichc Itest
c n1   n2   n3   ie   ip
c (repeat above line if ie.ne.-1 and more resonances wanted for same 
c      lattice; if ie=-1 read in another lattice with new name) 

C  READ 1,NAME,G,EM,NP,ichoice, ITEST (5A4,2F10.3,3I5)
C  READ 209, N1,N2,N3,IE,IP  (5I5)
C  G = anomalous magnetic moment
C  E = normalized emittance/pi
C  NP= # OF SUPERPERIODS
C  ichoice=1 choose MAD input (TWISS file, Tape12 made by MAD)
C  otherwise FIL11 made by SYNCH
C  ITEST=1 TO PRINT OUT WHAT WAS READ IN TAPE 11 (SYNCH) or 12 (MAD).
C
C  ORDER OF RESONANCES FROM N1 TO N2 IN STEPS OF N3
C  IE < 0 - READ IN ANOTHER LATTICE
C  IE = 0 - INTRINSIC,
C  IE > 0 - IMPERFECTIONS
C  IP=1 PRINT THE CONTRIBUTION OF EACH ELEMENT

c  modification for thin stop band correction quads at all the tune quads locations:
c  similar formulalism thin quad as for thin sextupole in depol-- Mei, Oct. 1, 2003
c  had to change how REF was read. REF is false if the lattice is not calculated with symmetry. In mad8 format,
c  This is indicated on the first line. However, madx format doesn't have this. So, added REF as part of read-in
c  now depol_madx and depol4RHIC are now the same. 

c      include 'dep_madx.format'

      IMPLICIT REAL*8 (A-H,O-Z)
      REAL*8 NU
      COMPLEX*16 KG,A,ANOR,B,B1,B2,C,CC,PHK
      COMPLEX*16 AA,II,CLEAR,DeltaB
      COMPLEX*16 SOVX
      LOGICAL REF, first, symm
      character*10 nm
      character ASGN
      common EL(7000),PSI(7000),nm(7000),
     1  BY(7000),GK(7000),RHOI(7000),XI1(7000),XI2(7000),ZZ(7000),
     2  gk2(7000),x(7000),ang,zsq,ref,itest,nel,jjnel,ZZP(7000)
      character*128 NAME
      DATA II/(0.,1.)/
      namelist /TWISS/ NAME
      namelist /gg/ G
      namelist /emittance/ EM
      namelist /const/ NP,ichoice,ITEST
      namelist /reso/ n1, n2, n3, ie, ip
      namelist /sym/ symm

      TWOPI=8.*datan(1.d0)
      K=0
      first =.true.

c ----open files for I/O---------
      open(unit=2, file='dep_madx.in')
 
  1   FORMAT(a20,2F10.2,8I5)
 999  READ (2,1) NAME,G,EM,NP,ICHOICE,ITEST
 991  READ (2,209,end=91,err=91) N1,N2,N3,IE,IP,REF,np
 209  FORMAT (5I5,L8,I5)
  
      write(*,*) "ICHOICE=",ICHOICE

      open(unit=12, file="blue.twiss")
      Open(3,file=Name)
      REF = .false.
      KK=K
      K=0
      KB=0
      IF(NP.LT.0) REF = .true.
      IF(NP.EQ.0) NP=1
      NP=IABS(NP)
      FNP=NP
      write(*,*) 'NP=',NP

      if (ichoice.eq.1) then
         call madtwiss
c      else
c         if(first) REWIND 11
c         call syntap11
      endif

      first = .false.
    
      IF(REF) ANG=ANG+ANG
      FANG=FNP*ANG/TWOPI
     
      DO J=2,NEL
         RHOI(J)=RHOI(J)/FANG
      enddo
c      WRITE(11,*) FANG,ANG
      ZRMS=DSQRT(ZSQ/jjnel)
      NU=FNP*PSI(NEL)
      IF(REF) NU=NU+NU
c      write(*,*) "NU,FNP,PSI(NFL)",NP,REF,NU,FNP,PSI(NEL),NEL
C ORDER OF RESONANCES FROM N1 TO N2 IN STEPS OF N3
C IE = -1 - READ IN ANOTHER LATTICE
C IE < -1 stop
C IE = 0 - INTRINSIC, IE GT 0 - IMPERFECTIONS

c 991  READ (2,209,end=91,err=91) N1,N2,N3,IE,IP
c  991  READ (2,reso)  
c      write(*,*) "n1:",n1,"n2:",n2,"n3:",n3
c      write(*,*) "ie:",ie,"ip:",ip
      if (ie.le.-2) stop

 92   IF(N3.LE.0) N3=1

      if (ie.ge.0) WRITE(3,8) NAME, NU,G,EM
8     FORMAT('1DEPOLARIZATION COMPONENTS FOR',a20,/'  NU=',F10.4,'
     1 G=',F10.4,/ ' INVARIANT EMITTANCE ',F10.3,' MRAD-MM')
      if (ie.gt.0) write(3,88) 1000*zrms
88    FORMAT (
     2 ' IMPERFECTION RESONANCES COMPUTED WITH RMS ORBIT DISPLACEMENT',
     31X,f7.4,' millimeters')
      WRITE(3, 200)
200   FORMAT(1X)
 
      if (ie.ge.0) WRITE(3, 201)
201   FORMAT(10H RESONANCE,7H     KP,5X,5X,5HGAMMA,8X,4HEPSR,8X,4HEPSI,
     1 7X,5HWIDTH)
 
      N=N1-N3
	  SELECT CASE (IE)
		CASE (:-1)
			GOTO 999
		CASE (0)
			GOTO 992
		CASE (1:)
			GOTO 993
	  END SELECT	
	 
 992  NF=NU/N3+1
      NFK = N3*NF
      NFG = N3-2*NFK
      N=-NFK
      IF(N1.NE.0) N=N1
      GO TO 995

 99   IF(IE.GT.0) GO TO 993
      N=NFG-N
      IF(N+NU.LT.0.) N=N-N3
      GO TO 995

 993  N=N+N3
      IF(N.EQ.0) N=N3

 995  CONTINUE
      ASQ=0.
      LL=1
      IF(IE.NE.0) N = IABS(N)
      FN=N
      FK=FN+NU
      IF(IE.NE.0) FK=DABS(FN)
      FN2=N2
      IF(DABS(FK).GT.FN2) GO TO 91
      TPI = TWOPI
      A=(0.,0.)
      AA=(0.,0.)
      IF(FK*G.lt.0.) then
         FK=-FK
         TPI=-TPI
      endif
      TH1=0.
      TH2=0.

      DO L=2,NEL
c         write(10,*) L,GK(L),RHOI(L),PSI(L),BY(L)
         
         I1=L-1
         I2=L
         TH1=TH2
         KG=GK(L)
         RI=RHOI(L)
         ELL=EL(I2)-EL(I1)
         TH=ELL*RI
         TH2=TH1+TH
c         write(*,*) I1,ZZ(I1),ZZ(I2),ZZP(I1),ZZP(I2),KG,RI,TH1
         IF(RI.EQ.0..AND.IE.GT.0) THEN
C     Imperfection, quad or kick
c        write(*,*) 'first=',A,(1.+FK)*CDEXP(II*FK*TH1)*(ZZP(I1)-ZZP(I2))
c        write(*,*) I1,ZZP(I1),ZZP(I2),TH1,FK
            A = A + (1.+FK)*CDEXP(II*FK*TH1)*(ZZP(I1)-ZZP(I2))
         go to 334 
         ENDIF
         IF(GK(L).EQ.0..AND.RHOI(L).EQ.0.) GO TO 333
c      write(11,*)I1,I2,PSI(I1),PSI(I2),BY(I1),BY(I2),
c     & EL(I1),EL(I2),GK2(I2),KG,RI 
         IF(ELL .eq. 0.0) then
c-------------handle thin quad----------------------------------
            if((IE .eq. 0).and.(gk(L).ne.0.)) then
               DeltaB=-gk(L)*DSQRT(BY(L))
               Coeff=-(1.+FK)
               A=A+Coeff*DeltaB
c               write(*,*) 'third=',A,Coeff*DeltaB
            endif
c---------------------------------------------------------------
            goto 334
         endif
         
         IF(IE.eq.0) then
c--------intrinsic resonance----------------------
            CHI1 = FK*TH1 -PSI(I1)*TPI
            CHI2 = FK*TH2 -PSI(I2)*TPI
            B1=DSQRT(BY(I1))*CDEXP(DCMPLX(0.D0,CHI1))
            B2=DSQRT(BY(I2))*CDEXP(DCMPLX(0.D0,CHI2))
            B=B1-B2
c            write(13,*) I1, RI,TH1,TH2,PSI(I1),PSI(I2)
         else
c--------imperfection resonance-------------------
            B1=ZZ(I1)*CDEXP(II*FK*TH1)
            B2=ZZ(I2)*CDEXP(II*FK*TH2)
c            write(*,*) I1,B1,B2,TH1,TH2
         endif
         
         PHB=FK*TH
         PHK=CDSQRT(KG)*ELL
         C=((CDCOS(PHK)-CDEXP(II*PHB))/(ELL*SOVX(PHK))  +II*FK*RI)
     1        * ((1.+FK)*KG-FK*(FK-G)*RI**2 )/((FK*RI)**2-KG)
     2        +II*(1.+FK)*RI
c         write(13,*) I1,C,PHK,KG,ELL
         CC=DCONJG(C)
         CLEAR =
     1        B1*C+B2*CC
c         write(*,*) 'Clear=',CLEAR,A
c         write(*,*) 'B=',B1,B2,C,CC
c     1        B1*(C+(1.+FK)*XI1(L)*RI)+B2*(CC+(1.+FK)*XI2(L)*RI)
         A=A+CLEAR
         IF(IP .EQ. 0) GO TO 333
         WRITE(3, *) nm(I2), I2, CLEAR, A
 400     FORMAT(' ELEMENT',2I4,  '   EPS=',2E12.6)

 333     CONTINUE
         if((IE .eq. 0).and.(gk2(L).ne.0.)) then
             DeltaB=-gk2(L)*x(L)*DSQRT(BY(L))
            Coeff=-(1.+FK)
            A=A+Coeff*DeltaB
c            write(*,*) 'secon=',A,Coeff*DeltaB
         endif
         
 334     continue
c         write(*,*) FK, nm(L), L, A

      enddo
c      NP=1
      TH2=0.
      IF(IE.eq.0) then
         ASGN = '+'
         IF(N.LT.0) ASGN='-'
         NK=IABS(N)
         GAM = DABS(FK/G)
         if(GAM .lt. 1.) goto 99
         betagam=sqrt(GAM**2-1.)
         A = A*NP/(2.*TWOPI)
         IF(REF) A=A+DCONJG(A)
         IF(MOD(N,NP).NE.0) A=0.
         FAC=DSQRT(EM)/1000.
         W=CDABS(A)*FAC
         ANOR=A*FAC
         ANOR=ANOR/DSQRT(betagam)
         W=W/DSQRT(betagam)
         K = K+1
         KB=KB+1
         if(NK .ge. NU) then
c            WRITE(*, *) FK,NK,ASGN,GAM,ANOR,W
            WRITE(3, 300) FK,NK,ASGN,GAM,ANOR,W
300      FORMAT(F10.2,2H =,I5,1X,A1,3H NU,F10.3,2F12.6,F12.8)
      else
c            WRITE(*, *) FK,ASGN,NK,GAM,ANOR,W
            WRITE(3, 301) FK,NK,GAM,ANOR,W
 301        FORMAT(F10.2,4H =  ,5H NU -,I3,F10.3,2F12.6,F12.8)
         endif

         GO TO 99
      else
c         write(*,*) A,TWOPI
         A=A*NP/TWOPI
         IF(REF) A=A+DCONJG(A)
         IF(MOD(N,NP).NE.0) A=0.
         GAM = DABS(FK/G)
         if(GAM .lt. 1.) goto 99
         AB=CDABS(A)
         K = K+1
c         write(*,*) A
         WRITE(3, 310) N,GAM,A,AB
310      FORMAT(I10,12X,F10.3,2F12.6,F12.8)

         GO TO 99
      endif

 91   STOP
      END

      COMPLEX*16 FUNCTION SOVX(Z)
      IMPLICIT REAL*8 (A-H,O-Z)
      COMPLEX*16 Z
      SOVX=(1.,0.)
      IF(CDABS(Z).GT.1.E-6) SOVX=CDSIN(Z)/Z
      RETURN
      END


      subroutine madtwiss
c      include 'dep_madx.format'
      implicit real*8(a-h,o-z)
      LOGICAL REF
c      character*40 title1
      character*80 title2
c      character*4 keyword
      character*10 name,type
      character*10 nm
      common EL(7000),PSI(7000),nm(7000),
     1     BY(7000),GK(7000),RHOI(7000),XI1(7000),XI2(7000),ZZ(7000),
     2     gk2(7000),x(7000),ang,zsq,ref,itest,nel,jjnel,zzp(7000)

      do i_line=1,52
         read(12,*)title2
c         write(*,*) title2, i_line
      enddo

c      ref=symm
      np=isup
      angsum=0.
      IF(ITEST.EQ.1) write (3,*) NEL
      pxx=0.
      xx=0.
c      do i=1,nel
      i=1
 701  read(12,*,end=700) name,type,
     +     el(i),eleng,angle,betx
     +     ,alfx,by(i),alfy,psi(i),zz(i),
     +     gk(i),gk2(i),xi1(i),xi2(i),x(i),px,zzp(i)
c      write(*,*) i, zzp(i)
      nm(i)=name
      RHOI(I)=0.
c -------Change sign of gk to conform to convention of main DEPOL program;
c     i.e. gk must be positive for vertical focusing
      if(eleng .ne. 0.) then
         gk(i)=gk(i)/eleng
         gk2(i)=gk2(i)/eleng
      endif
      gk(i)=-gk(i)
      IF (ANGLE .NE. 0) rhoi(i)=angle/eleng
c      write(13,*) rhoi(i),angle,eleng
      angsum=angsum+angle
c      write(41,102) name,eleng,angle,betx,alfx,by(i),alfy,
c     +     Amux,psi(i),x(i),zz(i),gk(i),gk2(i)
      if((gk(i) .ne. 0.0) .or. (gk2(i) .ne. 0.0)) then
         write(41,*) name, el(i), gk(i),gk2(i),by(i)
      endif
      IF(ITEST.eq.1) then
         WRITE(3,5) EL(I),PSI(I),BY(I),RHOI(I),GK(I),XI1(I),XI2(I),ZZ(I)
5     FORMAT(1X,8F12.3)
      endif
c     enddo
      i=i+1
      goto 701
 700  continue
      NEL=i-1

c      read(12,105)deltap,gamtr,circ
c      read(12,105)cosmux,qx,qxp,bxmax,dxmax
c      read(12,105)cosmuy,qy,qyp,bymax,dymax

      ZSQ=0.
      jjnel=0.
      ANG=0.
      IF(REF) NEL=NEL-1
      DO J=2,NEL
         IF(.not.(GK(J).EQ.0..AND.RHOI(J).EQ.0.)) then
            jjnel=jjnel+1
            ANG=ANG+RHOI(J)*(EL(J)-EL(J-1))
            ZSQ=ZSQ+ZZ(J)**2
c            write(14,*) J,GK(J),RHOI(J)
         endif
c      write(11,*) J,ANG,RHOI(J),EL(J),EL(J-1)
      enddo
      return
      end

